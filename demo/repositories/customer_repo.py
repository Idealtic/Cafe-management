"""CustomerRepository (Sơn — M6): Tra cứu & Đăng ký khách hàng thành viên (UC-13)."""
from __future__ import annotations

import sqlite3
from datetime import datetime
from typing import Any, Dict, List, Optional


class CustomerRepoError(Exception):
    def __init__(self, code: str, status: int = 400, **extra: Any):
        super().__init__(code)
        self.code = code
        self.status = status
        self.extra = extra


class CustomerRepository:
    def __init__(self, conn: sqlite3.Connection):
        self.conn = conn

    def _one(self, sql: str, params: tuple = ()) -> Optional[Dict[str, Any]]:
        row = self.conn.execute(sql, params).fetchone()
        return dict(row) if row is not None else None

    def _all(self, sql: str, params: tuple = ()) -> List[Dict[str, Any]]:
        return [dict(r) for r in self.conn.execute(sql, params).fetchall()]

    def search(self, phone: Optional[str] = None) -> List[Dict[str, Any]]:
        q = (phone or "").strip()
        if not q:
            return self._all(
                "SELECT customer_id, customer_code, full_name, phone, loyalty_points, customer_type "
                "FROM customers ORDER BY customer_id LIMIT 50"
            )
        exact = self._one(
            "SELECT customer_id, customer_code, full_name, phone, loyalty_points, customer_type "
            "FROM customers WHERE phone = ? OR UPPER(customer_code) = UPPER(?)",
            (q, q),
        )
        if exact:
            return [exact]
        like = f"%{q}%"
        return self._all(
            "SELECT customer_id, customer_code, full_name, phone, loyalty_points, customer_type "
            "FROM customers WHERE phone LIKE ? OR full_name LIKE ? ORDER BY customer_id LIMIT 20",
            (like, like),
        )

    def create_member(self, full_name: str, phone: str) -> Dict[str, Any]:
        clean_name = full_name.strip()
        clean_phone = phone.strip()
        if not clean_name or not clean_phone:
            raise CustomerRepoError("INVALID_CUSTOMER_DATA", 422)
        exists = self._one("SELECT customer_id FROM customers WHERE phone = ?", (clean_phone,))
        if exists:
            raise CustomerRepoError("PHONE_ALREADY_EXISTS", 409)
        row = self._one("SELECT COALESCE(MAX(customer_id), 0) AS mx FROM customers")
        next_num = int(row["mx"]) + 1 if row else 2
        code = f"KH{next_num:03d}"
        now = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        try:
            with self.conn:
                cur = self.conn.execute(
                    """
                    INSERT INTO customers (customer_code, full_name, phone, loyalty_points, customer_type, created_at)
                    VALUES (?, ?, ?, 0, 'MEMBER', ?)
                    """,
                    (code, clean_name, clean_phone, now),
                )
            return self._one(
                "SELECT customer_id, customer_code, full_name, phone, loyalty_points, customer_type "
                "FROM customers WHERE customer_id = ?",
                (cur.lastrowid,),
            )
        except sqlite3.IntegrityError as exc:
            raise CustomerRepoError("CUSTOMER_CONFLICT", 409, detail=str(exc))
