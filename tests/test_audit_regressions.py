from contextlib import closing
from pathlib import Path
import sqlite3
import tempfile
import unittest
from unittest.mock import patch

from fastapi.testclient import TestClient

from demo.db.connection import _upgrade_existing_db, get_readonly_connection
from demo.dependencies import get_db, get_optional_user
from demo.domain.models import PaymentResult, RefundResult
from demo.main import app
from demo.repositories.readonly_analytics_repo import ReadOnlyAnalyticsRepository
from demo.repositories.report_repo import ReportRepository
from demo.services.payment_service import PaymentSubsystemProxy


def sql(name):
    return (Path(__file__).resolve().parents[1] / "database" / f"{name}.sql").read_text(encoding="utf-8")


class AuditRegressions(unittest.TestCase):
    def setUp(self):
        self.db = sqlite3.connect(":memory:", check_same_thread=False)
        self.db.row_factory = sqlite3.Row
        self.db.executescript(sql("schema"))
        self.db.executescript(sql("seed_cafe"))
        self.user = {"employee_id": 2, "username": "cashier01", "full_name": "Thu ngân", "role": "CASHIER"}
        self.client = TestClient(app, raise_server_exceptions=False)
        app.dependency_overrides.update({get_db: lambda: self.db, get_optional_user: lambda: self.user})
        self.addCleanup(app.dependency_overrides.clear)
        self.addCleanup(self.client.close)
        self.addCleanup(self.db.close)

    def create(self, request_id, product=1, toppings=None):
        return self.client.post("/api/orders", json={
            "order_type": "TAKEAWAY", "request_id": request_id,
            "items": [{"product_id": product, "size_code": "S", "toppings": toppings or []}],
        })

    def cash(self, order_id):
        return self.client.post("/api/payments/checkout", json={"order_id": order_id, "cash_received": 200000})

    def test_stale_shift_and_manager_approval(self):
        self.db.execute("UPDATE orders SET status='CANCELLED' WHERE order_id=2")
        self.db.commit()
        result = self.client.post("/api/shifts/close", json={"shift_id": 1, "actual_cash": 100000})
        self.assertEqual(result.json().get("error"), "SHIFT_CHANGED")
        result = self.client.post("/api/shifts/close", json={"shift_id": 2, "actual_cash": 100000, "note": "Kiểm đếm lại"})
        self.assertEqual(result.json().get("status"), "AWAITING_APPROVAL")
        count = self.client.get("/api/shifts/current").json()["current_shift"]["close_count"]
        self.assertEqual(count["counted_by"], 2)
        self.user.update(role="MANAGER", employee_id=1)
        result = self.client.post("/api/shifts/close/approve", json={"shift_id": 2, "count_id": count["count_id"]})
        self.assertEqual(result.json().get("status"), "CLOSED")
        self.assertEqual(self.db.execute("SELECT closed_by FROM shifts WHERE shift_id=2").fetchone()[0], 1)

    def test_duplicate_and_conflicting_order_edits(self):
        first = self.create("sale-1")
        self.assertEqual(first.status_code, 201, first.text)
        order = first.json()
        self.assertEqual(self.create("sale-1").json()["order_id"], order["order_id"])
        self.assertEqual(self.create("sale-1", product=2).status_code, 409)
        detail = self.client.get(f"/api/pos/orders/{order['order_id']}")
        self.assertEqual(detail.json()["version"], order["version"])
        path = f"/api/orders/{order['order_id']}/items"
        items = [{"product_id": 2, "size_code": "S"}]
        self.assertEqual(self.client.put(path, json={"items": items, "version": order["version"]}).status_code, 200)
        stale = self.client.put(path, json={"items": [{"product_id": 3}], "version": order["version"]})
        self.assertEqual(stale.json().get("error"), "ORDER_VERSION_CONFLICT")
        self.db.execute("UPDATE products SET is_available=0 WHERE product_id=3")
        self.db.commit()
        stale_with_unavailable_product = self.client.put(
            path, json={"items": [{"product_id": 3}], "version": order["version"]}
        )
        self.assertEqual(stale_with_unavailable_product.status_code, 409)
        self.assertEqual(stale_with_unavailable_product.json().get("error"), "ORDER_VERSION_CONFLICT")
        self.assertEqual(self.client.get(f"/api/pos/orders/{order['order_id']}").json()["items"][0]["product_id"], 2)

    def test_missing_bom_and_sold_out_after_order(self):
        self.db.execute("DELETE FROM recipe_items WHERE product_id=7")
        self.db.commit()
        self.assertEqual(self.create("missing-bom", product=5, toppings=[{"product_id": 7}]).json().get("error"), "MISSING_BOM")
        order = self.create("sold-out").json()
        self.db.execute("UPDATE products SET is_available=0 WHERE product_id=1")
        self.db.commit()
        self.assertEqual(self.cash(order["order_id"]).json().get("error"), "PRODUCT_UNAVAILABLE")

    def test_cash_and_void_failure_roll_back(self):
        with patch.object(PaymentSubsystemProxy, "createPayment", return_value=PaymentResult(False, "FAILED")):
            self.assertEqual(self.cash(2).json().get("error"), "PAYMENT_FAILED")
        self.assertEqual(self.db.execute("SELECT stock_qty FROM ingredients WHERE ingredient_id=6").fetchone()[0], 180)
        self.assertEqual(self.cash(2).status_code, 200)
        self.user.update(role="MANAGER", employee_id=1)
        with patch.object(PaymentSubsystemProxy, "refundPayment", return_value=RefundResult(False, status="FAILED")):
            result = self.client.post("/api/orders/2/void", json={"reason": "Hủy mẫu"})
            self.assertEqual(result.json().get("error"), "REFUND_FAILED", result.text)
        self.assertEqual(self.db.execute("SELECT payment_status FROM orders WHERE order_id=2").fetchone()[0], "PAID")

    def test_pending_qr_closes_after_cash_or_sold_out(self):
        qr_request = {"order_id": 2, "method": "VIETQR"}
        qr = self.client.post("/api/payments/checkout", json=qr_request)
        self.assertEqual(qr.status_code, 200, qr.text)
        self.db.execute("UPDATE products SET is_available=0 WHERE product_id=5")
        self.db.commit()
        failure = self.client.post("/api/payments/vietqr/mock-callback", json={"transaction_ref": qr.json()["gateway_ref"]})
        self.assertEqual(failure.json().get("error"), "PRODUCT_UNAVAILABLE", failure.text)
        self.assertEqual(self.db.execute("SELECT status FROM payments WHERE payment_id=?", (qr.json()["payment_id"],)).fetchone()[0], "FAILED")

        self.db.execute("UPDATE products SET is_available=1 WHERE product_id=5")
        self.db.commit()
        qr = self.client.post("/api/payments/checkout", json=qr_request)
        self.assertEqual(qr.status_code, 200, qr.text)
        self.assertEqual(self.cash(2).status_code, 200)
        self.assertEqual(self.db.execute("SELECT status FROM payments WHERE payment_id=?", (qr.json()["payment_id"],)).fetchone()[0], "FAILED")

    def test_reports_use_collection_and_refund_dates(self):
        self.assertEqual(self.cash(2).status_code, 200)
        self.user.update(role="MANAGER", employee_id=1)
        void = self.client.post("/api/orders/2/void", json={"reason": "Hủy mẫu"})
        self.assertEqual(void.status_code, 200, void.text)
        self.db.execute("UPDATE payments SET paid_at='2026-12-11 09:00:00' WHERE order_id=2")
        self.db.execute("UPDATE orders SET updated_at='2026-12-12 09:00:00' WHERE order_id=2")
        report = ReportRepository(self.db)
        analytics = ReadOnlyAnalyticsRepository(self.db)
        for day, expected in (("2026-12-10", 0), ("2026-12-11", 92880), ("2026-12-12", -92880)):
            with self.subTest(day=day):
                overview = report.get_overview(day, day)
                self.assertEqual(overview["summary"]["total_revenue"], expected)
                self.assertEqual(sum(row["revenue"] for row in overview["revenue_by_day"]), expected)
                self.assertEqual(analytics.get_revenue_summary(day, day)["total_revenue"], expected)
        self.assertEqual(len(report.get_overview("2026-12-11", "2026-12-11")["top_products"]), 3)
        self.assertEqual(analytics.get_top_products("2026-12-10", "2026-12-12"), [])

    def test_analytics_database_path_with_special_characters(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "cà phê #1.db"
            with closing(sqlite3.connect(path)) as writable:
                self.db.backup(writable)
            with closing(get_readonly_connection(path)) as db:
                self.assertEqual(db.execute("SELECT COUNT(*) FROM orders").fetchone()[0], 2)

    def test_migration_preserves_orders(self):
        self.db.executescript("""
            DROP TABLE order_requests;
            DROP TABLE shift_close_counts;
            DROP INDEX idx_shifts_single_open;
            ALTER TABLE orders DROP COLUMN version;
        """)
        _upgrade_existing_db(self.db)
        _upgrade_existing_db(self.db)
        self.assertEqual(self.db.execute("SELECT version FROM orders WHERE order_id=2").fetchone()[0], 1)
        self.assertEqual(self.db.execute("PRAGMA integrity_check").fetchone()[0], "ok")
        self.assertEqual(self.create("after-migration").status_code, 201)
        self.db.executescript(sql("schema"))
        self.assertEqual(self.db.execute("PRAGMA integrity_check").fetchone()[0], "ok")

    def test_sql_stops_on_shortage_or_repeat(self):
        self.db.execute("UPDATE ingredients SET stock_qty=50 WHERE ingredient_id=6")
        self.db.commit()
        with self.assertRaises(sqlite3.IntegrityError):
            self.db.executescript(sql("transactions"))
        self.assertEqual(self.db.execute("SELECT payment_status FROM orders WHERE order_id=2").fetchone()[0], "UNPAID")
        self.db.execute("UPDATE ingredients SET stock_qty=180 WHERE ingredient_id=6")
        self.db.commit()
        self.db.executescript(sql("transactions"))
        with self.assertRaises(sqlite3.IntegrityError):
            self.db.executescript(sql("transactions"))
        self.assertEqual(self.db.execute("SELECT COUNT(*) FROM payments WHERE order_id=2").fetchone()[0], 1)
        self.assertEqual(self.db.execute("SELECT stock_qty FROM ingredients WHERE ingredient_id=6").fetchone()[0], 105)

    def test_sql_is_atomic_when_runner_continues_after_error(self):
        def execute_like_cli():
            errors = []
            statement = ""
            for line in sql("transactions").splitlines(keepends=True):
                statement += line
                if sqlite3.complete_statement(statement):
                    try:
                        self.db.execute(statement)
                    except sqlite3.Error as exc:
                        errors.append(exc)
                    statement = ""
            return errors

        def snapshot():
            queries = (
                "SELECT * FROM ingredients ORDER BY ingredient_id",
                "SELECT * FROM inventory_transactions ORDER BY tx_id",
                "SELECT customer_id, loyalty_points FROM customers ORDER BY customer_id",
                "SELECT * FROM orders ORDER BY order_id",
                "SELECT * FROM payments ORDER BY payment_id",
            )
            return [[tuple(row) for row in self.db.execute(query)] for query in queries]

        self.db.isolation_level = None
        self.db.execute("UPDATE ingredients SET stock_qty=50 WHERE ingredient_id=6")
        before_shortage = snapshot()
        self.assertTrue(execute_like_cli())
        self.assertFalse(self.db.in_transaction)
        self.assertEqual(snapshot(), before_shortage)

        self.db.execute("UPDATE ingredients SET stock_qty=180 WHERE ingredient_id=6")
        self.assertEqual(execute_like_cli(), [])
        self.assertEqual(self.db.execute("SELECT stock_qty FROM ingredients WHERE ingredient_id=6").fetchone()[0], 105)
        after_success = snapshot()
        self.assertTrue(execute_like_cli())
        self.assertFalse(self.db.in_transaction)
        self.assertEqual(snapshot(), after_success)


if __name__ == "__main__":
    unittest.main()
