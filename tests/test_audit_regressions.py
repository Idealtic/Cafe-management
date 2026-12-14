from contextlib import closing
from decimal import Decimal
from pathlib import Path
import sqlite3
import tempfile
import unittest
from unittest.mock import patch

from fastapi.testclient import TestClient

from demo.db.connection import _upgrade_existing_db, get_readonly_connection, init_db
from demo.dependencies import get_ai_service, get_db, get_optional_user
from demo.domain.models import AIAnswerDTO, DomainError, PaymentResult, RefundResult
from demo.main import app
from demo.repositories.inventory_repo import InventoryRepoError, InventoryRepository
from demo.repositories.readonly_analytics_repo import ReadOnlyAnalyticsRepository
from demo.repositories.report_repo import ReportRepository
from demo.repositories.shift_repo import ShiftRepository
from demo.services.auth_shift_service import AuthShiftService
from demo.services.inventory_service import InventorySubsystemProxy
from demo.services.notification_service import NotificationSubsystemProxy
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
        return self.client.post("/api/payments/checkout", json={"order_id": order_id, "version": 1, "cash_received": 200000})

    def test_ai_checks_role_before_opening_analytics(self):
        calls = []

        class AnalyticsStub:
            def askAnalyticsQuestion(self, question, date_range):
                return AIAnswerDTO(answer="Tổng hợp thử", mode="OFFLINE", data_snapshot={})

        def analytics():
            calls.append("opened")
            return AnalyticsStub()

        app.dependency_overrides[get_ai_service] = analytics
        body = {"question": "Doanh thu hôm nay?"}
        self.assertEqual(self.client.post("/api/ai/ask", json=body).status_code, 403)
        self.assertEqual(calls, [])
        user = self.user
        self.user = None
        self.assertEqual(self.client.post("/api/ai/ask", json=body).status_code, 401)
        self.assertEqual(calls, [])
        self.user = user
        self.user.update(role="MANAGER", employee_id=1)
        self.assertEqual(self.client.post("/api/ai/ask", json=body).status_code, 200)
        self.assertEqual(calls, ["opened"])

    def test_pos_topping_id_and_product_text_validation(self):
        for topping in ({"other_field": 7}, "7", 0, {"product_id": -7}):
            response = self.create("wrong-topping", product=5, toppings=[topping])
            self.assertEqual(response.status_code, 422, response.text)
        for n, topping in enumerate((7, {"product_id": 7})):
            response = self.create(f"topping-{n}", product=5, toppings=[topping])
            self.assertEqual(response.status_code, 201, response.text)
        self.user.update(role="MANAGER", employee_id=1)
        response = self.client.post("/api/menu/products", json={"category_id": 1, "sku": "   ", "name": "   ", "base_price": 20000})
        self.assertEqual(response.status_code, 422, response.text)
        response = self.client.put("/api/menu/products/1", json={"name": "   "})
        self.assertEqual(response.status_code, 422, response.text)

    def test_payment_quote_cash_fallback_with_and_without_qr_discount(self):
        self.db.execute("UPDATE promotions SET valid_from='2000-01-01', valid_to='2099-12-31'")
        self.db.commit()
        path = "/api/payments/checkout"
        quote_path = "/api/payments/quote"
        discounted = {"order_id": 2, "version": 1, "voucher_code": "CAFE10", "redeem_points": 2}
        qr = self.client.post(path, json={**discounted, "method": "VIETQR"})
        self.assertEqual(qr.status_code, 200, qr.text)
        quote = self.client.post(quote_path, json=discounted).json()["final_amount"]
        base_quote = self.client.post(quote_path, json={"order_id": 2, "version": 1}).json()["final_amount"]
        self.assertEqual(quote, qr.json()["final_amount"])
        self.assertEqual(base_quote, 92880)
        self.assertLess(quote, base_quote)
        cash = self.client.post(path, json={**discounted, "cash_received": quote})
        self.assertEqual(cash.status_code, 200, cash.text)
        self.assertEqual(cash.json()["change"], 0)
        self.assertEqual(cash.json()["points_redeemed"], 2)
        self.assertEqual(self.db.execute("SELECT status FROM payments WHERE payment_id=?", (qr.json()["payment_id"],)).fetchone()[0], "FAILED")

    def test_checkout_rejects_old_version_after_pos_changes_customer(self):
        old = next(o for o in self.client.get("/api/orders/unpaid").json() if o["order_id"] == 2)
        base = {"order_id": 2, "version": old["version"], "redeem_points": 1}
        endpoint = "/api/payments/checkout"
        qr = self.client.post(endpoint, json={**base, "method": "VIETQR"})
        self.assertEqual(qr.status_code, 200, qr.text)
        edit = self.client.put("/api/orders/2/items", json={
            "version": old["version"], "customer_id": 2, "items": [{"product_id": 5, "size_code": "S"}],
        })
        self.assertEqual(edit.status_code, 200, edit.text)
        queries = (
            "SELECT * FROM customers ORDER BY customer_id",
            "SELECT * FROM orders ORDER BY order_id",
            "SELECT * FROM payments ORDER BY payment_id",
            "SELECT * FROM ingredients ORDER BY ingredient_id",
            "SELECT * FROM inventory_transactions ORDER BY tx_id",
        )

        def snapshot():
            return [list(map(tuple, self.db.execute(query))) for query in queries]

        before = snapshot()
        for path, payload in (
            ("/api/payments/quote", base),
            (endpoint, {**base, "cash_received": 200000}),
            (endpoint, {**base, "method": "VIETQR"}),
        ):
            result = self.client.post(path, json=payload)
            self.assertEqual(result.status_code, 409, result.text)
            self.assertEqual(result.json()["error"], "ORDER_VERSION_CONFLICT")
        callback = self.client.post("/api/payments/vietqr/mock-callback", json={"transaction_ref": qr.json()["gateway_ref"]})
        self.assertEqual(callback.status_code, 409, callback.text)
        self.assertEqual(snapshot(), before)
        latest = {**base, "version": edit.json()["version"]}
        result = self.client.post("/api/payments/quote", json=latest)
        self.assertEqual(result.status_code, 200, result.text)

    def test_cash_requires_received_amount_and_checkout_requires_version(self):
        checkout = "/api/payments/checkout"
        for value in ({}, {"cash_received": None}):
            response = self.client.post(checkout, json={"order_id": 2, "version": 1, **value})
            self.assertEqual(response.status_code, 422, response.text)
            self.assertEqual(response.json()["error"], "CASH_RECEIVED_REQUIRED")
        for endpoint in (checkout, "/api/payments/quote"):
            response = self.client.post(endpoint, json={"order_id": 2, "cash_received": 200000})
            self.assertEqual(response.status_code, 422, response.text)
        self.assertEqual(self.db.execute("SELECT payment_status FROM orders WHERE order_id=2").fetchone()[0], "UNPAID")
        self.assertEqual(self.db.execute("SELECT COUNT(*) FROM payments WHERE order_id=2").fetchone()[0], 0)
        self.assertEqual(self.db.execute("SELECT stock_qty FROM ingredients WHERE ingredient_id=6").fetchone()[0], 180)

    def test_failed_qr_clears_preview_and_old_callback_cannot_clear_new_qr(self):
        self.db.execute("UPDATE promotions SET valid_from='2000-01-01', valid_to='2099-12-31'")
        self.db.commit()
        path = "/api/payments/checkout"
        cb = "/api/payments/vietqr/mock-callback"
        payload = {"order_id": 2, "version": 1, "method": "VIETQR", "voucher_code": "CAFE10", "redeem_points": 2}
        first = self.client.post(path, json=payload).json()
        self.db.execute("UPDATE products SET is_available=0 WHERE product_id=5")
        self.db.commit()
        self.assertEqual(self.client.post(cb, json={"transaction_ref": first["gateway_ref"]}).status_code, 409)
        values = self.db.execute("SELECT promotion_id, discount_amount, points_redeemed, final_amount FROM orders WHERE order_id=2").fetchone()
        self.assertEqual(tuple(values), (None, 0, 0, 92880))
        self.db.execute("UPDATE products SET is_available=1 WHERE product_id=5")
        self.db.commit()
        second = self.client.post(path, json=payload).json()
        self.assertEqual(self.client.post(cb, json={"transaction_ref": first["gateway_ref"]}).status_code, 409)
        self.assertEqual(self.db.execute("SELECT final_amount FROM orders WHERE order_id=2").fetchone()[0], second["final_amount"])
        response = self.client.post(cb, json={"transaction_ref": second["gateway_ref"]})
        self.assertEqual(response.status_code, 200, response.text)
        self.assertTrue(self.client.post(cb, json={"transaction_ref": second["gateway_ref"]}).json()["idempotent"])

    def test_legacy_password_database_is_preserved_and_reported(self):
        with tempfile.TemporaryDirectory() as temp:
            original = Path(temp) / "old.db"
            new = Path(temp) / "new.db"
            init_db(original)
            legacy = "a" * 64
            with closing(sqlite3.connect(original)) as conn, conn:
                conn.execute("UPDATE employees SET password_hash=? WHERE employee_id=1", (legacy,))
            with self.assertLogs("uvicorn.error", level="WARNING") as logged:
                init_db(original)
            self.assertIn("SHA-256 cũ", "\n".join(logged.output))
            with closing(sqlite3.connect(original)) as conn:
                self.assertEqual(conn.execute("SELECT password_hash FROM employees WHERE employee_id=1").fetchone()[0], legacy)
            init_db(new)
            with self.assertNoLogs("uvicorn.error", level="WARNING"):
                init_db(new)
            with closing(sqlite3.connect(new)) as conn:
                self.assertTrue(conn.execute("SELECT password_hash FROM employees WHERE employee_id=1").fetchone()[0].startswith("pbkdf2_sha256$"))

    def test_barista_shift_view_hides_cash_metrics_and_history(self):
        self.db.execute("UPDATE orders SET status='CANCELLED' WHERE order_id=2")
        self.db.commit()
        close = self.client.post("/api/shifts/close", json={"shift_id": 2, "actual_cash": 100000, "note": "Lệch quỹ nội bộ"})
        self.assertEqual(close.status_code, 200, close.text)

        self.user.update(role="BARISTA", employee_id=3, username="barista01")
        barista_api = self.client.get("/api/shifts/current")
        self.assertEqual(barista_api.status_code, 200, barista_api.text)
        payload = barista_api.json()
        self.assertEqual(payload["recent_shifts"], [])
        self.assertEqual(set(payload["current_shift"].keys()), {"shift_id", "status", "opened_at", "opened_by_name"})
        for secret_key in ("opening_cash", "expected_cash", "actual_cash", "cash_sales", "vietqr_sales", "paid_orders", "variance", "note", "close_count"):
            self.assertNotIn(secret_key, payload["current_shift"])

        barista_html = self.client.get("/shifts")
        self.assertEqual(barista_html.status_code, 200)
        for hidden_fragment in ('id="shiftKpis"', 'id="shiftHistBody"', "Lịch sử Ca làm việc"):
            self.assertNotIn(hidden_fragment, barista_html.text)

        for role, emp_id in (("CASHIER", 2), ("MANAGER", 1)):
            self.user.update(role=role, employee_id=emp_id)
            staff_api = self.client.get("/api/shifts/current")
            self.assertEqual(staff_api.status_code, 200, staff_api.text)
            staff_payload = staff_api.json()
            self.assertGreaterEqual(len(staff_payload["recent_shifts"]), 1)
            self.assertIn("opening_cash", staff_payload["current_shift"])
            self.assertIn("expected_cash", staff_payload["current_shift"])
            self.assertIsNotNone(staff_payload["current_shift"]["close_count"])
            staff_html = self.client.get("/shifts")
            self.assertIn('id="shiftKpis"', staff_html.text)
            self.assertIn('id="shiftHistBody"', staff_html.text)

        count_id = staff_payload["current_shift"]["close_count"]["count_id"]
        self.assertEqual(self.client.post("/api/shifts/close/approve", json={"shift_id": 2, "count_id": count_id}).status_code, 200)
        self.user.update(role="BARISTA", employee_id=3)
        closed_barista = self.client.get("/api/shifts/current").json()
        self.assertEqual(closed_barista, {"current_shift": None, "recent_shifts": []})

    def test_shift_and_inventory_apis_reject_non_finite_numbers(self):
        self.db.execute("UPDATE orders SET status='CANCELLED' WHERE order_id=2")
        self.db.commit()
        self.user.update(role="MANAGER", employee_id=1)
        headers = {"Content-Type": "application/json"}
        bad_tokens = ("1e309", "-1e309", "NaN", "Infinity", '"Infinity"', '"NaN"', "true")

        for token in bad_tokens:
            res = self.client.post("/api/shifts/close", content=f'{{"shift_id": 2, "actual_cash": {token}}}', headers=headers)
            self.assertEqual(res.status_code, 422, f"close {token}: {res.text}")
            pay = self.client.post(
                "/api/payments/checkout",
                content=f'{{"order_id": 2, "version": 1, "method": "CASH", "cash_received": {token}}}',
                headers=headers,
            )
            self.assertEqual(pay.status_code, 422, f"checkout {token}: {pay.text}")

        expected_cash = self.client.get("/api/shifts/current").json()["current_shift"]["expected_cash"]
        self.assertEqual(self.client.post("/api/shifts/close", json={"shift_id": 2, "actual_cash": expected_cash}).status_code, 200)

        for token in bad_tokens:
            res = self.client.post("/api/shifts/open", content=f'{{"opening_cash": {token}}}', headers=headers)
            self.assertEqual(res.status_code, 422, f"open {token}: {res.text}")
        self.assertEqual(self.client.get("/api/shifts/current").status_code, 200)

        for token in bad_tokens:
            p_create = self.client.post(
                "/api/menu/products",
                content=f'{{"category_id": 1, "sku": "INF-1", "name": "Inf", "base_price": {token}}}',
                headers=headers,
            )
            self.assertEqual(p_create.status_code, 422, f"product create {token}: {p_create.text}")
            p_update = self.client.put("/api/menu/products/1", content=f'{{"base_price": {token}}}', headers=headers)
            self.assertEqual(p_update.status_code, 422, f"product update {token}: {p_update.text}")
            bom = self.client.put(
                "/api/menu/products/1/bom",
                content=f'{{"items": [{{"ingredient_id": 1, "size_code": "S", "quantity_required": {token}}}]}}',
                headers=headers,
            )
            self.assertEqual(bom.status_code, 422, f"bom {token}: {bom.text}")
            ing_stock = self.client.post(
                "/api/inventory/ingredients",
                content=f'{{"code": "ING-INF", "name": "Inf", "unit": "g", "stock_qty": {token}, "min_threshold": 10}}',
                headers=headers,
            )
            self.assertEqual(ing_stock.status_code, 422, f"ing stock {token}: {ing_stock.text}")
            ing_min = self.client.post(
                "/api/inventory/ingredients",
                content=f'{{"code": "ING-INF", "name": "Inf", "unit": "g", "stock_qty": 10, "min_threshold": {token}}}',
                headers=headers,
            )
            self.assertEqual(ing_min.status_code, 422, f"ing min {token}: {ing_min.text}")
            for tx_type in ("RESTOCK", "ADJUST"):
                restock = self.client.post(
                    "/api/inventory/restock",
                    content=f'{{"ingredient_id": 1, "tx_type": "{tx_type}", "qty": {token}}}',
                    headers=headers,
                )
                self.assertEqual(restock.status_code, 422, f"restock {tx_type} {token}: {restock.text}")

        self.assertEqual(self.client.post("/api/menu/categories", json={"name": "   "}).status_code, 422)
        self.assertEqual(
            self.client.post("/api/inventory/ingredients", json={"code": "   ", "name": "   ", "unit": "g"}).status_code,
            422,
        )
        self.assertEqual(self.client.get("/api/menu/products").status_code, 200)
        self.assertEqual(self.client.get("/api/inventory/ingredients").status_code, 200)

    def test_shift_and_inventory_services_reject_non_finite_numbers(self):
        shift_svc = AuthShiftService(
            self.db, ShiftRepository(self.db), lambda a, b: False, lambda u: "", lambda t: None
        )
        inv_repo = InventoryRepository(self.db)
        inv_svc = InventorySubsystemProxy(inv_repo)

        for bad in (float("inf"), float("-inf"), float("nan"), True):
            with self.assertRaises(DomainError) as open_err:
                shift_svc.open_shift(1, bad)
            self.assertEqual(open_err.exception.status, 422)
            with self.assertRaises(DomainError) as close_err:
                shift_svc.close_shift(1, 2, bad)
            self.assertEqual(close_err.exception.status, 422)

            with self.assertRaises(InventoryRepoError) as prod_err:
                inv_repo.create_product(1, "INF-SKU", "Inf", bad)
            self.assertEqual(prod_err.exception.status, 422)
            with self.assertRaises(InventoryRepoError) as upd_err:
                inv_repo.update_product(1, {"base_price": bad})
            self.assertEqual(upd_err.exception.status, 422)
            with self.assertRaises(InventoryRepoError) as bom_err:
                inv_repo.replace_product_bom(1, [{"ingredient_id": 1, "size_code": "S", "quantity_required": bad}])
            self.assertEqual(bom_err.exception.status, 422)
            with self.assertRaises(InventoryRepoError) as ing_err:
                inv_repo.create_ingredient("INF-I", "Inf", "g", bad, 0)
            self.assertEqual(ing_err.exception.status, 422)
            with self.assertRaises(InventoryRepoError) as add_err:
                inv_repo.add_stock(1, bad)
            self.assertEqual(add_err.exception.status, 422)

        for bad_dec in (Decimal("Infinity"), Decimal("-Infinity"), Decimal("NaN"), Decimal("1e400")):
            with self.assertRaises(InventoryRepoError) as restock_err:
                inv_svc.restockIngredient(1, bad_dec, 1, "test", "RESTOCK")
            self.assertEqual(restock_err.exception.status, 422)

    def test_low_stock_observer_accepts_empty_snapshot(self):
        notifications = NotificationSubsystemProxy()
        notifications.alertLowStock([{"ingredient_id": 1}])
        self.assertEqual(notifications.manager.currentAlerts(), [{"ingredient_id": 1}])
        notifications.alertLowStock([])
        self.assertEqual(notifications.manager.currentAlerts(), [])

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
        qr_request = {"order_id": 2, "version": 1, "method": "VIETQR"}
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
