"""PosKdsRepository (Chi) — Truy cập dữ liệu cho SCR-02 (POS/Bàn) và SCR-03 (KDS).

Pure Data Access Layer (Lesson5-AM Slide 10): chỉ thực hiện SQLite parameterized queries (NFR-02).
Nghiệp vụ tính giá, kiểm tra tồn kho, chuyển/gộp bàn và thông báo KDS nằm tại PosKdsService + Domain.
"""
from __future__ import annotations

import sqlite3
from datetime import datetime
from typing import Any, Dict, List, Optional


class RepoError(Exception):
    def __init__(self, code: str, status: int = 400, **extra: Any):
        super().__init__(code)
        self.code, self.status, self.extra = code, status, extra


def _now() -> str:
    return datetime.now().strftime("%Y-%m-%d %H:%M:%S")


class PosKdsRepository:
    def __init__(self, conn: sqlite3.Connection):
        self.conn = conn

    def _all(self, sql: str, params: tuple = ()) -> List[Dict[str, Any]]:
        cur = self.conn.execute(sql, params)
        cols = [d[0] for d in cur.description]
        return [dict(zip(cols, r)) for r in cur.fetchall()]

    def _one(self, sql: str, params: tuple = ()) -> Optional[Dict[str, Any]]:
        rows = self._all(sql, params)
        return rows[0] if rows else None

    # ---------- ca & bàn ----------
    def open_shift_id(self) -> Optional[int]:
        r = self._one("SELECT shift_id FROM shifts WHERE status='OPEN' ORDER BY shift_id DESC LIMIT 1")
        return int(r["shift_id"]) if r else None

    def list_tables_raw(self) -> List[Dict[str, Any]]:
        return self._all(
            "SELECT table_id, table_code, area_name, capacity, status FROM cafe_tables "
            "ORDER BY area_name, table_code"
        )

    def list_open_orders_for_tables(self) -> List[Dict[str, Any]]:
        return self._all(
            "SELECT order_id, order_code, table_id, status, payment_status, subtotal_amount "
            "FROM orders WHERE table_id IS NOT NULL AND status IN ('NEW','PENDING','PREPARING','READY') "
            "ORDER BY order_id"
        )

    def get_table(self, table_id: int) -> Optional[Dict[str, Any]]:
        return self._one(
            "SELECT table_id, table_code, area_name, capacity, status FROM cafe_tables WHERE table_id=?",
            (table_id,),
        )

    def set_table_status(self, table_id: Optional[int], status: str) -> None:
        if table_id is not None:
            self.conn.execute("UPDATE cafe_tables SET status=? WHERE table_id=?", (status, table_id))

    def open_order_count(self, table_id: int, exclude_order: Optional[int] = None) -> int:
        r = self._one(
            "SELECT COUNT(*) AS n FROM orders WHERE table_id=? AND order_id<>? "
            "AND status IN ('NEW','PENDING','PREPARING','READY')",
            (table_id, exclude_order or -1),
        )
        return int(r["n"]) if r else 0

    def release_table_if_idle(self, table_id: Optional[int], exclude_order: Optional[int] = None) -> None:
        if table_id is not None and self.open_order_count(table_id, exclude_order) == 0:
            self.set_table_status(table_id, "AVAILABLE")

    # ---------- thực đơn cho POS ----------
    def list_active_categories(self) -> List[Dict[str, Any]]:
        return self._all(
            "SELECT category_id, name FROM categories WHERE is_active=1 ORDER BY display_order, category_id"
        )

    def list_active_products(self) -> List[Dict[str, Any]]:
        return self._all(
            "SELECT product_id, category_id, sku, name, base_price, is_topping, is_available "
            "FROM products WHERE is_active=1 ORDER BY category_id, name"
        )

    def list_recipe_sizes(self) -> List[Dict[str, Any]]:
        return self._all("SELECT DISTINCT product_id, size_code FROM recipe_items")

    def get_products_by_ids(self, ids: List[int]) -> Dict[int, Dict[str, Any]]:
        if not ids:
            return {}
        uniq = sorted({int(pid) for pid in ids})
        ph = ",".join("?" * len(uniq))
        rows = self._all(
            f"SELECT product_id, name, base_price, is_topping, is_available, is_active "
            f"FROM products WHERE product_id IN ({ph})",
            tuple(uniq),
        )
        return {int(p["product_id"]): p for p in rows}

    def set_product_availability(self, product_id: int, is_available: bool) -> int:
        cur = self.conn.execute(
            "UPDATE products SET is_available=? WHERE product_id=? AND is_active=1",
            (1 if is_available else 0, product_id),
        )
        return int(cur.rowcount)

    # ---------- đơn hàng ----------
    def _new_order_code(self, attempt: int = 0) -> str:
        day = datetime.now().strftime("%Y%m%d")
        r = self._one("SELECT COALESCE(MAX(order_id), 0) AS mx FROM orders")
        return "ORD-%s-%04d" % (day, int(r["mx"] if r else 0) + 1 + attempt)

    def get_order_request(self, employee_id: int, request_id: str):
        return self._one("SELECT request_body, response_body FROM order_requests WHERE employee_id=? AND request_id=?", (employee_id, request_id))

    def insert_order_request(self, employee_id: int, request_id: str, request_body: str, response_body: str) -> None:
        self.conn.execute("INSERT INTO order_requests VALUES (?, ?, ?, ?)", (employee_id, request_id, request_body, response_body))

    def insert_order(
        self,
        shift_id: int,
        employee_id: int,
        customer_id: int,
        table_id: Optional[int],
        order_type: str,
        vat_rate: float,
    ) -> int:
        now = _now()
        for attempt in range(5):
            code = self._new_order_code(attempt)
            try:
                cur = self.conn.execute(
                    "INSERT INTO orders(order_code, shift_id, employee_id, customer_id, table_id, order_type, "
                    "payment_status, status, subtotal_amount, discount_amount, points_earned, points_redeemed, "
                    "vat_rate, final_amount, created_at, updated_at) "
                    "VALUES (?,?,?,?,?,?, 'UNPAID','NEW', 0,0,0,0, ?,0, ?,?)",
                    (code, shift_id, employee_id, customer_id, table_id, order_type, vat_rate, now, now),
                )
                return int(cur.lastrowid)
            except sqlite3.IntegrityError as exc:
                if "order_code" in str(exc) and attempt < 4:
                    continue
                raise
        raise RepoError("ORDER_CODE_CONFLICT", 409)

    def insert_order_items(self, order_id: int, lines: List[Dict[str, Any]]) -> None:
        for l in lines:
            cur = self.conn.execute(
                "INSERT INTO order_items(order_id, product_id, parent_order_item_id, quantity, size_code, "
                "sugar_level, ice_level, unit_price_at_order, discount_rate_at_order, item_status, note) "
                "VALUES (?,?,NULL,?,?,?,?,?,0,'PENDING',?)",
                (
                    order_id,
                    l["product_id"],
                    l["quantity"],
                    l["size_code"],
                    l["sugar_level"],
                    l["ice_level"],
                    l["unit_price"],
                    l["note"],
                ),
            )
            parent = cur.lastrowid
            for t in l["toppings"]:
                self.conn.execute(
                    "INSERT INTO order_items(order_id, product_id, parent_order_item_id, quantity, size_code, "
                    "unit_price_at_order, discount_rate_at_order, item_status) VALUES (?,?,?,?, 'STD', ?,0,'PENDING')",
                    (order_id, t["product_id"], parent, l["quantity"], t["unit_price"]),
                )

    def update_order_totals(
        self,
        order_id: int,
        subtotal: float,
        vat_rate: float,
        final_amount: float,
        reset_promo: bool = False,
    ) -> None:
        if reset_promo:
            self.conn.execute(
                "UPDATE orders SET version=version+1, subtotal_amount=?, promotion_id=NULL, discount_amount=0, points_redeemed=0, "
                "vat_rate=?, final_amount=?, updated_at=? WHERE order_id=?",
                (subtotal, vat_rate, final_amount, _now(), order_id),
            )
        else:
            self.conn.execute(
                "UPDATE orders SET subtotal_amount=?, discount_amount=0, vat_rate=?, final_amount=?, "
                "updated_at=? WHERE order_id=?",
                (subtotal, vat_rate, final_amount, _now(), order_id),
            )

    def get_order(self, order_id: int) -> Optional[Dict[str, Any]]:
        o = self._one(
            "SELECT o.*, t.table_code, c.customer_code, c.full_name AS customer_name, "
            "c.loyalty_points, s.status AS shift_status "
            "FROM orders o "
            "LEFT JOIN cafe_tables t ON t.table_id=o.table_id "
            "LEFT JOIN customers c ON c.customer_id=o.customer_id "
            "LEFT JOIN shifts s ON s.shift_id=o.shift_id "
            "WHERE o.order_id=?",
            (order_id,),
        )
        if not o:
            return None
        o["items"] = self.get_order_items(order_id)
        return o

    def get_order_items(self, order_id: int) -> List[Dict[str, Any]]:
        rows = self._all(
            "SELECT i.order_item_id, i.parent_order_item_id, i.product_id, p.name, i.quantity, i.size_code, "
            "i.sugar_level, i.ice_level, i.unit_price_at_order, i.note FROM order_items i "
            "JOIN products p ON p.product_id=i.product_id WHERE i.order_id=? ORDER BY i.order_item_id",
            (order_id,),
        )
        mains = [dict(r, toppings=[]) for r in rows if r["parent_order_item_id"] is None]
        idx = {m["order_item_id"]: m for m in mains}
        for r in rows:
            if r["parent_order_item_id"] is not None and r["parent_order_item_id"] in idx:
                idx[r["parent_order_item_id"]]["toppings"].append(
                    {"product_id": r["product_id"], "name": r["name"], "unit_price": r["unit_price_at_order"]}
                )
        return mains

    def delete_order_items(self, order_id: int) -> None:
        self.conn.execute("DELETE FROM order_items WHERE order_id=?", (order_id,))

    def update_order_customer(self, order_id: int, customer_id: int) -> None:
        self.conn.execute(
            "UPDATE orders SET customer_id=?, updated_at=? WHERE order_id=?",
            (customer_id, _now(), order_id),
        )

    def mark_order_cancelled(self, order_id: int, reason: str) -> int:
        cur = self.conn.execute(
            "UPDATE orders SET status='CANCELLED', void_reason=?, updated_at=? "
            "WHERE order_id=? AND payment_status='UNPAID' AND status='NEW'",
            (reason, _now(), order_id),
        )
        return int(cur.rowcount)

    # ---------- chuyển / gộp bàn & xử lý payments liên quan ----------
    def get_open_orders_on_table(self, table_id: int) -> List[Dict[str, Any]]:
        return self._all(
            "SELECT order_id, payment_status, status FROM orders "
            "WHERE table_id=? AND status IN ('NEW','PENDING','PREPARING','READY') ORDER BY order_id",
            (table_id,),
        )

    def get_draft_order_on_table(self, table_id: int) -> Optional[Dict[str, Any]]:
        return self._one(
            "SELECT order_id FROM orders WHERE table_id=? AND status='NEW' "
            "AND payment_status='UNPAID' ORDER BY order_id LIMIT 1",
            (table_id,),
        )

    def move_orders_table(self, source_table_id: int, target_table_id: int) -> None:
        self.conn.execute(
            "UPDATE orders SET version=version+1, table_id=?, updated_at=? WHERE table_id=? "
            "AND status IN ('NEW','PENDING','PREPARING','READY')",
            (target_table_id, _now(), source_table_id),
        )

    def move_order_items(self, source_order_id: int, target_order_id: int) -> None:
        self.conn.execute(
            "UPDATE order_items SET order_id=? WHERE order_id=?",
            (target_order_id, source_order_id),
        )

    def sum_order_items_subtotal(self, order_id: int) -> float:
        r = self._one(
            "SELECT COALESCE(SUM(quantity*unit_price_at_order),0) AS s FROM order_items WHERE order_id=?",
            (order_id,),
        )
        return float(r["s"]) if r else 0.0

    def count_pending_payments_for_orders(self, order_ids: List[int]) -> int:
        if not order_ids:
            return 0
        uniq = sorted({int(oid) for oid in order_ids})
        ph = ",".join("?" * len(uniq))
        r = self._one(
            f"SELECT COUNT(*) AS n FROM payments WHERE order_id IN ({ph}) AND status='PENDING'",
            tuple(uniq),
        )
        return int(r["n"]) if r else 0

    def count_non_failed_payments_for_order(self, order_id: int) -> int:
        r = self._one(
            "SELECT COUNT(*) AS n FROM payments WHERE order_id=? AND status!='FAILED'",
            (order_id,),
        )
        return int(r["n"]) if r else 0

    def invalidate_pending_payments(self, order_id: int) -> int:
        cur = self.conn.execute(
            "UPDATE payments SET status='FAILED' WHERE order_id=? AND status='PENDING'",
            (order_id,),
        )
        return int(cur.rowcount)

    def delete_failed_payments_for_order(self, order_id: int) -> None:
        self.conn.execute(
            "DELETE FROM payments WHERE order_id=? AND status='FAILED'",
            (order_id,),
        )

    def delete_order_by_id(self, order_id: int) -> None:
        self.conn.execute("DELETE FROM orders WHERE order_id=?", (order_id,))

    # ---------- KDS ----------
    def kds_queue(self) -> List[Dict[str, Any]]:
        orders = self._all(
            "SELECT o.order_id, o.order_code, o.order_type, o.status, o.created_at, o.updated_at, t.table_code, "
            "(SELECT MIN(p.paid_at) FROM payments p WHERE p.order_id=o.order_id AND p.status='SUCCESS') AS paid_at "
            "FROM orders o LEFT JOIN cafe_tables t ON t.table_id=o.table_id "
            "WHERE o.payment_status='PAID' AND o.status IN ('PENDING','PREPARING','READY') "
            "ORDER BY COALESCE(paid_at, o.created_at), o.order_id"
        )
        for o in orders:
            o["items"] = self.get_order_items(o["order_id"])
        return orders

    def get_order_status_row(self, order_id: int) -> Optional[Dict[str, Any]]:
        return self._one(
            "SELECT order_id, status, payment_status, table_id FROM orders WHERE order_id=?",
            (order_id,),
        )

    def update_order_status_raw(self, order_id: int, expected_status: str, new_status: str) -> int:
        cur = self.conn.execute(
            "UPDATE orders SET status=?, updated_at=? WHERE order_id=? AND status=?",
            (new_status, _now(), order_id, expected_status),
        )
        if cur.rowcount > 0:
            self.conn.execute(
                "UPDATE order_items SET item_status=? WHERE order_id=?",
                (new_status, order_id),
            )
        return int(cur.rowcount)

    def get_table_code_for_order(self, order_id: int) -> Optional[str]:
        t = self._one(
            "SELECT t.table_code FROM orders o LEFT JOIN cafe_tables t ON t.table_id=o.table_id "
            "WHERE o.order_id=?",
            (order_id,),
        )
        return (t or {}).get("table_code")
