"""InventoryRepository (Phú — M4): truy cập dữ liệu Thực đơn, BOM & Kho nguyên liệu.

Khớp models/04_Architecture_Subsys/subsys_inventory và models/06_Class_Patterns/pattern_di:
- Khai báo abstraction IInventoryRepository (DIP) & hiện thực SQLite InventoryRepository
- 100% Parameterized Query (NFR-02)
- Chia sẻ chung 1 sqlite3.Connection với OrderCheckoutService để bảo toàn ACID (NFR-05).
"""
from __future__ import annotations

import math
import sqlite3
from abc import ABC, abstractmethod
from datetime import datetime
from typing import Any, Dict, List, Optional, Tuple


def _now() -> str:
    return datetime.now().strftime("%Y-%m-%d %H:%M:%S")


class InventoryRepoError(Exception):
    def __init__(self, code: str, status: int = 400, **extra: Any):
        super().__init__(code)
        self.code = code
        self.status = status
        self.extra = extra


def _require_finite_number(
    value: Any, code: str, *, allow_zero: bool = True, allow_negative: bool = False
) -> float:
    if isinstance(value, bool):
        raise InventoryRepoError(code, 422)
    try:
        num = float(value)
    except (TypeError, ValueError) as exc:
        raise InventoryRepoError(code, 422) from exc
    if not math.isfinite(num):
        raise InventoryRepoError(code, 422)
    if not allow_negative and num < 0:
        raise InventoryRepoError(code, 422)
    if not allow_zero and num == 0:
        raise InventoryRepoError(code, 422)
    return num


def _require_non_blank(value: Any, code: str) -> str:
    text = str(value).strip() if value is not None else ""
    if not text:
        raise InventoryRepoError(code, 422)
    return text


class IInventoryRepository(ABC):
    @abstractmethod
    def find_recipes(self, product_ids: List[int]) -> List[Dict[str, Any]]: ...

    @abstractmethod
    def get_ingredients_by_ids(self, ingredient_ids: List[int]) -> Dict[int, Dict[str, Any]]: ...

    @abstractmethod
    def get_order_items_raw(self, order_id: int) -> List[Dict[str, Any]]: ...

    @abstractmethod
    def atomic_deduct(self, ingredient_id: int, req_qty: float) -> int: ...

    @abstractmethod
    def add_stock(self, ingredient_id: int, delta: float) -> int: ...

    @abstractmethod
    def insert_transaction(
        self,
        ingredient_id: int,
        tx_type: str,
        qty_change: float,
        employee_id: int,
        order_id: Optional[int] = None,
        note: Optional[str] = None,
    ) -> int: ...

    @abstractmethod
    def find_below_threshold(self) -> List[Dict[str, Any]]: ...

    @abstractmethod
    def get_deduct_transactions_for_order(self, order_id: int) -> List[Dict[str, Any]]: ...


class InventoryRepository(IInventoryRepository):
    def __init__(self, conn: sqlite3.Connection):
        self.conn = conn

    def _all(self, sql: str, params: tuple = ()) -> List[Dict[str, Any]]:
        return [dict(r) for r in self.conn.execute(sql, params).fetchall()]

    def _one(self, sql: str, params: tuple = ()) -> Optional[Dict[str, Any]]:
        row = self.conn.execute(sql, params).fetchone()
        return dict(row) if row is not None else None

    # ---------- BOM & Inventory ACID primitives ----------
    def find_recipes(self, product_ids: List[int]) -> List[Dict[str, Any]]:
        if not product_ids:
            return []
        uniq = sorted({int(pid) for pid in product_ids})
        ph = ",".join("?" * len(uniq))
        return self._all(
            f"""
            SELECT r.product_id, r.ingredient_id, r.size_code, r.quantity_required, r.note,
                   i.code AS ingredient_code, i.name AS ingredient_name, i.unit, i.stock_qty, i.min_threshold
            FROM recipe_items r
            JOIN ingredients i ON i.ingredient_id = r.ingredient_id
            WHERE r.product_id IN ({ph})
            ORDER BY r.product_id, r.size_code, r.ingredient_id
            """,
            tuple(uniq),
        )

    def get_ingredients_by_ids(self, ingredient_ids: List[int]) -> Dict[int, Dict[str, Any]]:
        if not ingredient_ids:
            return {}
        uniq = sorted({int(iid) for iid in ingredient_ids})
        ph = ",".join("?" * len(uniq))
        rows = self._all(
            f"SELECT ingredient_id, code, name, unit, stock_qty, min_threshold, updated_at "
            f"FROM ingredients WHERE ingredient_id IN ({ph})",
            tuple(uniq),
        )
        return {int(r["ingredient_id"]): r for r in rows}

    def get_order_items_raw(self, order_id: int) -> List[Dict[str, Any]]:
        return self._all(
            """
            SELECT oi.order_item_id, oi.parent_order_item_id, oi.product_id, oi.quantity, oi.size_code,
                   p.is_active, p.is_available
            FROM order_items oi JOIN products p ON p.product_id=oi.product_id
            WHERE oi.order_id = ?
            ORDER BY oi.order_item_id
            """,
            (order_id,),
        )

    def atomic_deduct(self, ingredient_id: int, req_qty: float) -> int:
        """Trừ kho nguyên tử chống tồn kho âm (NFR-05): trả rowcount (1 = đủ, 0 = thiếu kho)."""
        req_qty = _require_finite_number(req_qty, "INVALID_QTY", allow_zero=False)
        cur = self.conn.execute(
            """
            UPDATE ingredients
            SET stock_qty = ROUND(stock_qty - ?, 4), updated_at = ?
            WHERE ingredient_id = ? AND stock_qty >= ?
            """,
            (req_qty, _now(), ingredient_id, req_qty),
        )
        return int(cur.rowcount)

    def add_stock(self, ingredient_id: int, delta: float) -> int:
        delta = _require_finite_number(delta, "INVALID_QTY", allow_zero=True, allow_negative=True)
        cur = self.conn.execute(
            """
            UPDATE ingredients
            SET stock_qty = ROUND(stock_qty + ?, 4), updated_at = ?
            WHERE ingredient_id = ? AND (stock_qty + ?) >= 0
            """,
            (delta, _now(), ingredient_id, delta),
        )
        return int(cur.rowcount)

    def insert_transaction(
        self,
        ingredient_id: int,
        tx_type: str,
        qty_change: float,
        employee_id: int,
        order_id: Optional[int] = None,
        note: Optional[str] = None,
    ) -> int:
        cur = self.conn.execute(
            """
            INSERT INTO inventory_transactions (ingredient_id, order_id, employee_id, tx_type, qty_change, note, created_at)
            VALUES (?, ?, ?, ?, ?, ?, ?)
            """,
            (ingredient_id, order_id, employee_id, tx_type, qty_change, note, _now()),
        )
        return int(cur.lastrowid)

    def find_below_threshold(self) -> List[Dict[str, Any]]:
        return self._all(
            """
            SELECT ingredient_id, code, name, unit, stock_qty, min_threshold, updated_at
            FROM ingredients
            WHERE stock_qty <= min_threshold
            ORDER BY (stock_qty - min_threshold) ASC, ingredient_id
            """
        )

    def get_deduct_transactions_for_order(self, order_id: int) -> List[Dict[str, Any]]:
        return self._all(
            """
            SELECT tx_id, ingredient_id, qty_change
            FROM inventory_transactions
            WHERE order_id = ? AND tx_type = 'DEDUCT'
            ORDER BY tx_id
            """,
            (order_id,),
        )

    # ---------- UC-09: CRUD Danh mục, Món & Định lượng BOM ----------
    def list_categories(self) -> List[Dict[str, Any]]:
        return self._all("SELECT category_id, name, display_order, is_active FROM categories ORDER BY display_order, category_id")

    def create_category(self, name: str, display_order: int = 0) -> Dict[str, Any]:
        clean_name = _require_non_blank(name, "INVALID_CATEGORY_NAME")
        try:
            with self.conn:
                cur = self.conn.execute(
                    "INSERT INTO categories (name, display_order, is_active) VALUES (?, ?, 1)",
                    (clean_name, display_order),
                )
            return self._one("SELECT * FROM categories WHERE category_id = ?", (cur.lastrowid,))
        except sqlite3.IntegrityError:
            raise InventoryRepoError("CATEGORY_EXISTS", 409)

    def list_products_with_bom(self) -> List[Dict[str, Any]]:
        prods = self._all(
            """
            SELECT p.product_id, p.category_id, c.name AS category_name,
                   p.sku, p.name, p.base_price, p.is_topping, p.is_available, p.is_active
            FROM products p
            JOIN categories c ON c.category_id = p.category_id
            ORDER BY c.display_order, p.is_topping, p.product_id
            """
        )
        boms = self._all(
            """
            SELECT r.product_id, r.ingredient_id, r.size_code, r.quantity_required, r.note,
                   i.code AS ingredient_code, i.name AS ingredient_name, i.unit
            FROM recipe_items r
            JOIN ingredients i ON i.ingredient_id = r.ingredient_id
            ORDER BY r.product_id, r.size_code, r.ingredient_id
            """
        )
        by_prod: Dict[int, List[Dict[str, Any]]] = {}
        for b in boms:
            by_prod.setdefault(int(b["product_id"]), []).append(b)
        for p in prods:
            p["bom"] = by_prod.get(int(p["product_id"]), [])
        return prods

    def create_product(
        self,
        category_id: int,
        sku: str,
        name: str,
        base_price: float,
        is_topping: bool = False,
        is_available: bool = True,
    ) -> Dict[str, Any]:
        clean_sku = _require_non_blank(sku, "INVALID_PRODUCT_SKU").upper()
        clean_name = _require_non_blank(name, "INVALID_PRODUCT_NAME")
        clean_price = _require_finite_number(base_price, "INVALID_BASE_PRICE", allow_zero=True)
        try:
            with self.conn:
                cur = self.conn.execute(
                    """
                    INSERT INTO products (category_id, sku, name, base_price, is_topping, is_available, is_active)
                    VALUES (?, ?, ?, ?, ?, ?, 1)
                    """,
                    (
                        category_id,
                        clean_sku,
                        clean_name,
                        clean_price,
                        1 if is_topping else 0,
                        1 if is_available else 0,
                    ),
                )
            return self._one("SELECT * FROM products WHERE product_id = ?", (cur.lastrowid,))
        except sqlite3.IntegrityError as exc:
            raise InventoryRepoError("PRODUCT_CONFLICT", 409, detail=str(exc))

    def update_product(self, product_id: int, fields: Dict[str, Any]) -> Dict[str, Any]:
        allowed = ("category_id", "sku", "name", "base_price", "is_topping", "is_available", "is_active")
        updates: List[Tuple[str, Any]] = []
        for k in allowed:
            if k in fields and fields[k] is not None:
                val = fields[k]
                if k in ("is_topping", "is_available", "is_active"):
                    val = 1 if val else 0
                elif k == "sku":
                    val = _require_non_blank(val, "INVALID_PRODUCT_SKU").upper()
                elif k == "name":
                    val = _require_non_blank(val, "INVALID_PRODUCT_NAME")
                elif k == "base_price":
                    val = _require_finite_number(val, "INVALID_BASE_PRICE", allow_zero=True)
                updates.append((k, val))
        if not updates:
            row = self._one("SELECT * FROM products WHERE product_id = ?", (product_id,))
            if not row:
                raise InventoryRepoError("PRODUCT_NOT_FOUND", 404)
            return row
        set_clause = ", ".join(f"{k} = ?" for k, _ in updates)
        params = [v for _, v in updates] + [product_id]
        try:
            with self.conn:
                cur = self.conn.execute(f"UPDATE products SET {set_clause} WHERE product_id = ?", tuple(params))
                if cur.rowcount == 0:
                    raise InventoryRepoError("PRODUCT_NOT_FOUND", 404)
            return self._one("SELECT * FROM products WHERE product_id = ?", (product_id,))
        except sqlite3.IntegrityError as exc:
            raise InventoryRepoError("PRODUCT_CONFLICT", 409, detail=str(exc))

    def replace_product_bom(self, product_id: int, items: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        prod = self._one("SELECT product_id FROM products WHERE product_id = ?", (product_id,))
        if not prod:
            raise InventoryRepoError("PRODUCT_NOT_FOUND", 404)
        validated_items = [
            (
                int(it["ingredient_id"]),
                str(it["size_code"]).upper(),
                _require_finite_number(it["quantity_required"], "INVALID_BOM_ITEM", allow_zero=False),
                it.get("note"),
            )
            for it in items
        ]
        try:
            with self.conn:
                self.conn.execute("DELETE FROM recipe_items WHERE product_id = ?", (product_id,))
                for ingredient_id, size_code, qty_req, note in validated_items:
                    self.conn.execute(
                        """
                        INSERT INTO recipe_items (product_id, ingredient_id, size_code, quantity_required, note)
                        VALUES (?, ?, ?, ?, ?)
                        """,
                        (product_id, ingredient_id, size_code, qty_req, note),
                    )
        except sqlite3.IntegrityError as exc:
            raise InventoryRepoError("INVALID_BOM_ITEM", 422, detail=str(exc))
        return self.find_recipes([product_id])

    # ---------- UC-10: Kho nguyên liệu & Nhật ký giao dịch ----------
    def list_ingredients(self) -> List[Dict[str, Any]]:
        return self._all(
            """
            SELECT ingredient_id, code, name, unit, stock_qty, min_threshold, updated_at,
                   CASE WHEN stock_qty <= min_threshold THEN 1 ELSE 0 END AS is_low
            FROM ingredients
            ORDER BY is_low DESC, ingredient_id
            """
        )

    def create_ingredient(self, code: str, name: str, unit: str, stock_qty: float, min_threshold: float) -> Dict[str, Any]:
        clean_code = _require_non_blank(code, "INVALID_INGREDIENT_CODE").upper()
        clean_name = _require_non_blank(name, "INVALID_INGREDIENT_NAME")
        clean_stock = _require_finite_number(stock_qty, "INVALID_STOCK_QTY", allow_zero=True)
        clean_threshold = _require_finite_number(min_threshold, "INVALID_MIN_THRESHOLD", allow_zero=True)
        try:
            with self.conn:
                cur = self.conn.execute(
                    """
                    INSERT INTO ingredients (code, name, unit, stock_qty, min_threshold, updated_at)
                    VALUES (?, ?, ?, ?, ?, ?)
                    """,
                    (clean_code, clean_name, unit, clean_stock, clean_threshold, _now()),
                )
            return self._one("SELECT * FROM ingredients WHERE ingredient_id = ?", (cur.lastrowid,))
        except sqlite3.IntegrityError as exc:
            raise InventoryRepoError("INGREDIENT_CONFLICT", 409, detail=str(exc))

    def list_transactions(self, limit: int = 50) -> List[Dict[str, Any]]:
        return self._all(
            """
            SELECT it.tx_id, it.ingredient_id, i.code AS ingredient_code, i.name AS ingredient_name, i.unit,
                   it.order_id, o.order_code, it.employee_id, e.full_name AS employee_name,
                   it.tx_type, it.qty_change, it.note, it.created_at
            FROM inventory_transactions it
            JOIN ingredients i ON i.ingredient_id = it.ingredient_id
            JOIN employees e ON e.employee_id = it.employee_id
            LEFT JOIN orders o ON o.order_id = it.order_id
            ORDER BY it.tx_id DESC
            LIMIT ?
            """,
            (limit,),
        )
