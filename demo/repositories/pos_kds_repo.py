"""PosKdsRepository (Chi) — truy cập dữ liệu cho SCR-02 (POS/Bàn) và SCR-03 (KDS).

Mọi truy vấn dùng parameterized query (NFR-02). Dùng chung sqlite3.Connection của request
(Depends(get_db)). Không phụ thuộc row_factory: kết quả luôn được đổi sang dict.
"""
from __future__ import annotations

import sqlite3
from datetime import datetime
from typing import Any, Dict, List, Optional

SIZE_SURCHARGE = {"S": 0, "STD": 0, "M": 5000, "L": 10000}
VAT_RATE = 0.08
OPEN_STATUSES = ("NEW", "PENDING", "PREPARING", "READY")
KDS_TRANSITIONS = {"PENDING": "PREPARING", "PREPARING": "READY", "READY": "SERVED"}


class RepoError(Exception):
    def __init__(self, code: str, status: int = 400, **extra: Any):
        super().__init__(code)
        self.code, self.status, self.extra = code, status, extra


def _now() -> str:
    return datetime.now().strftime("%Y-%m-%d %H:%M:%S")


def _norm_pct(val: Any) -> str:
    """Chuẩn hóa sugar_level / ice_level sang TEXT NOT NULL dạng '100%' khớp schema.sql."""
    if val is None or str(val).strip() == "":
        return "100%"
    s = str(val).strip()
    return s if s.endswith("%") else f"{s}%"


class PosKdsRepository:
    def __init__(self, conn: sqlite3.Connection):
        self.conn = conn

    # ---------- helpers ----------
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
        return r["shift_id"] if r else None

    def list_tables(self) -> List[Dict[str, Any]]:
        tables = self._all("SELECT table_id, table_code, area_name, capacity, status FROM cafe_tables "
                           "ORDER BY area_name, table_code")
        open_orders = self._all(
            "SELECT order_id, order_code, table_id, status, payment_status, subtotal_amount FROM orders "
            "WHERE table_id IS NOT NULL AND status IN ('NEW','PENDING','PREPARING','READY') ORDER BY order_id")
        by_table: Dict[int, List[Dict[str, Any]]] = {}
        for o in open_orders:
            by_table.setdefault(o["table_id"], []).append(o)
        for t in tables:
            t["open_orders"] = by_table.get(t["table_id"], [])
        return tables

    def get_table(self, table_id: int) -> Optional[Dict[str, Any]]:
        return self._one("SELECT table_id, table_code, area_name, capacity, status FROM cafe_tables "
                         "WHERE table_id=?", (table_id,))

    def set_table_status(self, table_id: Optional[int], status: str) -> None:
        if table_id is not None:
            self.conn.execute("UPDATE cafe_tables SET status=? WHERE table_id=?", (status, table_id))

    def open_order_count(self, table_id: int, exclude_order: Optional[int] = None) -> int:
        r = self._one("SELECT COUNT(*) AS n FROM orders WHERE table_id=? AND order_id<>? "
                      "AND status IN ('NEW','PENDING','PREPARING','READY')", (table_id, exclude_order or -1))
        return r["n"] if r else 0

    def release_table_if_idle(self, table_id: Optional[int], exclude_order: Optional[int] = None) -> None:
        if table_id is not None and self.open_order_count(table_id, exclude_order) == 0:
            self.set_table_status(table_id, "AVAILABLE")

    # ---------- thực đơn cho POS ----------
    def menu(self) -> Dict[str, Any]:
        cats = self._all("SELECT category_id, name FROM categories WHERE is_active=1 "
                         "ORDER BY display_order, category_id")
        prods = self._all("SELECT product_id, category_id, sku, name, base_price, is_topping, is_available "
                          "FROM products WHERE is_active=1 ORDER BY category_id, name")
        rec_sizes = self._all("SELECT DISTINCT product_id, size_code FROM recipe_items")
        size_order = {"S": 0, "M": 1, "L": 2, "STD": 3}
        by_prod: Dict[int, List[str]] = {}
        for r in rec_sizes:
            by_prod.setdefault(int(r["product_id"]), []).append(r["size_code"])
        for p in prods:
            sz = sorted(by_prod.get(int(p["product_id"]), []), key=lambda x: size_order.get(x, 9))
            p["sizes"] = sz if sz else (["STD"] if p["is_topping"] else ["S", "M", "L"])
        return {
            "categories": cats,
            "products": [p for p in prods if not p["is_topping"]],
            "toppings": [p for p in prods if p["is_topping"]],
            "size_surcharge": SIZE_SURCHARGE,
        }

    def set_product_availability(self, product_id: int, is_available: bool) -> Dict[str, Any]:
        with self.conn:
            cur = self.conn.execute("UPDATE products SET is_available=? WHERE product_id=? AND is_active=1",
                                    (1 if is_available else 0, product_id))
        if cur.rowcount == 0:
            raise RepoError("PRODUCT_NOT_FOUND", 404)
        return {"product_id": product_id, "is_available": bool(is_available)}

    # ---------- đơn hàng ----------
    def _new_order_code(self, attempt: int = 0) -> str:
        day = datetime.now().strftime("%Y%m%d")
        r = self._one("SELECT COALESCE(MAX(order_id), 0) AS mx FROM orders")
        return "ORD-%s-%04d" % (day, int(r["mx"] if r else 0) + 1 + attempt)

    def _price_items(self, items: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        """Kiểm tra & tính giá từng dòng (chưa ghi DB). Trả danh sách dòng chính kèm topping."""
        ids = {int(i["product_id"]) for i in items}
        for i in items:
            ids.update(int(t["product_id"]) for t in i.get("toppings", []))
        if not ids:
            raise RepoError("EMPTY_ORDER", 422)
        ph = ",".join("?" * len(ids))
        prods = {p["product_id"]: p for p in self._all(
            "SELECT product_id, name, base_price, is_topping, is_available, is_active FROM products "
            "WHERE product_id IN (%s)" % ph, tuple(ids))}
        lines = []
        for i in items:
            pid, qty = int(i["product_id"]), int(i.get("quantity", 1))
            size = i.get("size_code", "S")
            p = prods.get(pid)
            if p is None or not p["is_active"] or p["is_topping"]:
                raise RepoError("PRODUCT_NOT_FOUND", 422, product_id=pid)
            if not p["is_available"]:
                raise RepoError("PRODUCT_UNAVAILABLE", 409, product_id=pid, name=p["name"])
            if qty <= 0 or size not in SIZE_SURCHARGE:
                raise RepoError("INVALID_ITEM", 422, product_id=pid)
            tops = []
            for t in i.get("toppings", []):
                tp = prods.get(int(t["product_id"]))
                if tp is None or not tp["is_topping"] or not tp["is_active"]:
                    raise RepoError("TOPPING_NOT_FOUND", 422, product_id=int(t["product_id"]))
                if not tp["is_available"]:
                    raise RepoError("PRODUCT_UNAVAILABLE", 409, product_id=tp["product_id"], name=tp["name"])
                tops.append({"product_id": tp["product_id"], "unit_price": tp["base_price"]})
            lines.append({"product_id": pid, "quantity": qty, "size_code": size,
                          "sugar_level": _norm_pct(i.get("sugar_level")),
                          "ice_level": _norm_pct(i.get("ice_level")),
                          "note": i.get("note"), "unit_price": p["base_price"] + SIZE_SURCHARGE[size],
                          "toppings": tops})
        return lines

    @staticmethod
    def _subtotal(lines: List[Dict[str, Any]]) -> int:
        return sum(l["quantity"] * (l["unit_price"] + sum(t["unit_price"] for t in l["toppings"])) for l in lines)

    def _insert_items(self, order_id: int, lines: List[Dict[str, Any]]) -> None:
        for l in lines:
            cur = self.conn.execute(
                "INSERT INTO order_items(order_id, product_id, parent_order_item_id, quantity, size_code, "
                "sugar_level, ice_level, unit_price_at_order, discount_rate_at_order, item_status, note) "
                "VALUES (?,?,NULL,?,?,?,?,?,0,'PENDING',?)",
                (order_id, l["product_id"], l["quantity"], l["size_code"], l["sugar_level"], l["ice_level"],
                 l["unit_price"], l["note"]))
            parent = cur.lastrowid
            for t in l["toppings"]:
                self.conn.execute(
                    "INSERT INTO order_items(order_id, product_id, parent_order_item_id, quantity, size_code, "
                    "unit_price_at_order, discount_rate_at_order, item_status) VALUES (?,?,?,?, 'STD', ?,0,'PENDING')",
                    (order_id, t["product_id"], parent, l["quantity"], t["unit_price"]))

    def _write_totals(self, order_id: int, subtotal: int) -> None:
        final = round(subtotal * (1 + VAT_RATE))
        self.conn.execute("UPDATE orders SET subtotal_amount=?, discount_amount=0, vat_rate=?, final_amount=?, "
                          "updated_at=? WHERE order_id=?", (subtotal, VAT_RATE, final, _now(), order_id))

    def validated_lines(self, items: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        return self._price_items(items)

    def create_order(self, shift_id: int, employee_id: int, customer_id: int, order_type: str,
                     table_id: Optional[int], lines: List[Dict[str, Any]]) -> Dict[str, Any]:
        if order_type == "DINE_IN":
            t = self.get_table(table_id) if table_id else None
            if t is None:
                raise RepoError("TABLE_REQUIRED", 422)
        else:
            table_id = None
        with self.conn:
            for attempt in range(5):
                code = self._new_order_code(attempt)
                try:
                    cur = self.conn.execute(
                        "INSERT INTO orders(order_code, shift_id, employee_id, customer_id, table_id, order_type, "
                        "payment_status, status, subtotal_amount, discount_amount, points_earned, points_redeemed, "
                        "vat_rate, final_amount, created_at, updated_at) "
                        "VALUES (?,?,?,?,?,?, 'UNPAID','NEW', 0,0,0,0, ?,0, ?,?)",
                        (code, shift_id, employee_id, customer_id, table_id, order_type, VAT_RATE, _now(), _now()))
                    break
                except sqlite3.IntegrityError as e:
                    if "order_code" not in str(e) or attempt == 4:
                        raise
            oid = cur.lastrowid
            self._insert_items(oid, lines)
            self._write_totals(oid, self._subtotal(lines))
            self.set_table_status(table_id, "OCCUPIED")
        return self.get_order(oid)

    def get_order(self, order_id: int) -> Optional[Dict[str, Any]]:
        o = self._one(
            "SELECT o.*, t.table_code, c.customer_code, c.full_name AS customer_name, c.loyalty_points "
            "FROM orders o "
            "LEFT JOIN cafe_tables t ON t.table_id=o.table_id "
            "LEFT JOIN customers c ON c.customer_id=o.customer_id "
            "WHERE o.order_id=?",
            (order_id,),
        )
        if not o:
            return None
        o["items"] = self._order_items(order_id)
        return o

    def _order_items(self, order_id: int) -> List[Dict[str, Any]]:
        rows = self._all(
            "SELECT i.order_item_id, i.parent_order_item_id, i.product_id, p.name, i.quantity, i.size_code, "
            "i.sugar_level, i.ice_level, i.unit_price_at_order, i.note FROM order_items i "
            "JOIN products p ON p.product_id=i.product_id WHERE i.order_id=? ORDER BY i.order_item_id", (order_id,))
        mains = [dict(r, toppings=[]) for r in rows if r["parent_order_item_id"] is None]
        idx = {m["order_item_id"]: m for m in mains}
        for r in rows:
            if r["parent_order_item_id"] is not None and r["parent_order_item_id"] in idx:
                idx[r["parent_order_item_id"]]["toppings"].append(
                    {"product_id": r["product_id"], "name": r["name"], "unit_price": r["unit_price_at_order"]})
        return mains

    def replace_items(self, order_id: int, lines: List[Dict[str, Any]]) -> Dict[str, Any]:
        with self.conn:
            self.conn.execute("DELETE FROM order_items WHERE order_id=?", (order_id,))
            self._insert_items(order_id, lines)
            self._write_totals(order_id, self._subtotal(lines))
        return self.get_order(order_id)

    def set_customer(self, order_id: int, customer_id: int) -> None:
        with self.conn:
            self.conn.execute("UPDATE orders SET customer_id=?, updated_at=? WHERE order_id=?",
                              (customer_id, _now(), order_id))

    def cancel_order(self, order_id: int, reason: str) -> Dict[str, Any]:
        o = self.get_order(order_id)
        if not o:
            raise RepoError("ORDER_NOT_FOUND", 404)
        if o["payment_status"] != "UNPAID" or o["status"] != "NEW":
            raise RepoError("ORDER_NOT_CANCELLABLE", 409)
        with self.conn:
            self.conn.execute("UPDATE orders SET status='CANCELLED', void_reason=?, updated_at=? WHERE order_id=?",
                              (reason, _now(), order_id))
            self.release_table_if_idle(o["table_id"], exclude_order=order_id)
        return self.get_order(order_id)

    # ---------- chuyển / gộp bàn ----------
    def transfer_tables(self, source_id: int, target_id: int, mode: str) -> Dict[str, Any]:
        if source_id == target_id or mode not in ("MOVE", "MERGE"):
            raise RepoError("INVALID_TRANSFER", 422)
        src, dst = self.get_table(source_id), self.get_table(target_id)
        if not src or not dst:
            raise RepoError("TABLE_NOT_FOUND", 404)
        src_orders = self._all("SELECT order_id, payment_status, status FROM orders WHERE table_id=? AND status IN "
                               "('NEW','PENDING','PREPARING','READY') ORDER BY order_id", (source_id,))
        if not src_orders:
            raise RepoError("SOURCE_TABLE_EMPTY", 409)
        with self.conn:
            if mode == "MOVE":
                if dst["status"] != "AVAILABLE":
                    raise RepoError("TARGET_TABLE_OCCUPIED", 409)
                self.conn.execute("UPDATE orders SET table_id=?, updated_at=? WHERE table_id=? AND status IN "
                                  "('NEW','PENDING','PREPARING','READY')", (target_id, _now(), source_id))
            else:  # MERGE: chỉ gộp các đơn nháp NEW/UNPAID của bàn nguồn vào đơn nháp của bàn đích
                dst_order = self._one("SELECT order_id FROM orders WHERE table_id=? AND status='NEW' "
                                      "AND payment_status='UNPAID' ORDER BY order_id LIMIT 1", (target_id,))
                drafts = [o for o in src_orders if o["status"] == "NEW" and o["payment_status"] == "UNPAID"]
                if not dst_order or len(drafts) != len(src_orders):
                    raise RepoError("MERGE_REQUIRES_DRAFT_ORDERS", 409)
                for o in drafts:
                    self.conn.execute("UPDATE order_items SET order_id=? WHERE order_id=?",
                                      (dst_order["order_id"], o["order_id"]))
                    self.conn.execute("DELETE FROM orders WHERE order_id=?", (o["order_id"],))
                sub = self._one("SELECT COALESCE(SUM(quantity*unit_price_at_order),0) AS s FROM order_items "
                                "WHERE order_id=?", (dst_order["order_id"],))["s"]
                self._write_totals(dst_order["order_id"], sub)
            self.set_table_status(source_id, "AVAILABLE")
            self.set_table_status(target_id, "OCCUPIED")
        return {"source_table_id": source_id, "target_table_id": target_id, "mode": mode}

    # ---------- KDS ----------
    def kds_queue(self) -> List[Dict[str, Any]]:
        orders = self._all(
            "SELECT o.order_id, o.order_code, o.order_type, o.status, o.created_at, o.updated_at, t.table_code, "
            "(SELECT MIN(p.paid_at) FROM payments p WHERE p.order_id=o.order_id AND p.status='SUCCESS') AS paid_at "
            "FROM orders o LEFT JOIN cafe_tables t ON t.table_id=o.table_id "
            "WHERE o.payment_status='PAID' AND o.status IN ('PENDING','PREPARING','READY') "
            "ORDER BY COALESCE(paid_at, o.created_at), o.order_id")
        # FIFO theo thời điểm thanh toán thành công (không đổi khi đơn chuyển trạng thái)
        for o in orders:
            o["items"] = self._order_items(o["order_id"])
        return orders

    def update_order_status(self, order_id: int, new_status: str) -> Dict[str, Any]:
        o = self._one("SELECT order_id, status, payment_status, table_id FROM orders WHERE order_id=?", (order_id,))
        if not o:
            raise RepoError("ORDER_NOT_FOUND", 404)
        if o["payment_status"] != "PAID":
            raise RepoError("ORDER_NOT_PAID", 409)
        if KDS_TRANSITIONS.get(o["status"]) != new_status:
            raise RepoError("INVALID_TRANSITION", 409, current=o["status"], requested=new_status)
        try:
            with self.conn:
                cur = self.conn.execute("UPDATE orders SET status=?, updated_at=? WHERE order_id=? AND status=?",
                                        (new_status, _now(), order_id, o["status"]))
                if cur.rowcount == 0:
                    raise RepoError("INVALID_TRANSITION", 409, current="CHANGED", requested=new_status)
                self.conn.execute("UPDATE order_items SET item_status=? WHERE order_id=?", (new_status, order_id))
                if new_status == "SERVED":
                    self.release_table_if_idle(o["table_id"], exclude_order=order_id)
        except sqlite3.DatabaseError as e:  # Trigger trg_block_order_update_closed_shift
            raise RepoError("SHIFT_CLOSED", 409, detail=str(e))
        t = self._one("SELECT t.table_code FROM orders o LEFT JOIN cafe_tables t ON t.table_id=o.table_id "
                      "WHERE o.order_id=?", (order_id,))
        return {"order_id": order_id, "status": new_status, "table_code": (t or {}).get("table_code")}
