"""ShiftRepository (Sơn — M5): Truy cập dữ liệu Ca làm việc & Nhân viên (Pure Data Access).

Chỉ chứa các thao tác đọc/ghi SQLite; toàn bộ logic đối soát quỹ, kiểm tra đơn mở
và xác thực đăng nhập nằm tại AuthShiftService + Domain layer (Lesson5-AM Slide 10).
"""
from __future__ import annotations

import sqlite3
from datetime import datetime
from typing import Any, Dict, List, Optional


def _now() -> str:
    return datetime.now().strftime("%Y-%m-%d %H:%M:%S")


class ShiftRepoError(Exception):
    def __init__(self, code: str, status: int = 400, **extra: Any):
        super().__init__(code)
        self.code = code
        self.status = status
        self.extra = extra


class ShiftRepository:
    def __init__(self, conn: sqlite3.Connection):
        self.conn = conn

    def _one(self, sql: str, params: tuple = ()) -> Optional[Dict[str, Any]]:
        row = self.conn.execute(sql, params).fetchone()
        return dict(row) if row is not None else None

    def _all(self, sql: str, params: tuple = ()) -> List[Dict[str, Any]]:
        return [dict(r) for r in self.conn.execute(sql, params).fetchall()]

    def find_employee_by_username(self, username: str) -> Optional[Dict[str, Any]]:
        return self._one(
            "SELECT employee_id, username, password_hash, full_name, role, is_active "
            "FROM employees WHERE username = ?",
            (username.strip(),),
        )

    def find_active_employee_by_id(self, employee_id: int) -> Optional[Dict[str, Any]]:
        return self._one(
            "SELECT employee_id, username, full_name, role, is_active "
            "FROM employees WHERE employee_id = ?",
            (employee_id,),
        )

    def get_open_shift_raw(self) -> Optional[Dict[str, Any]]:
        return self._one(
            """
            SELECT s.*, e.full_name AS opened_by_name
            FROM shifts s
            JOIN employees e ON e.employee_id = s.opened_by
            WHERE s.status = 'OPEN'
            ORDER BY s.shift_id DESC
            LIMIT 1
            """
        )

    def get_shift_payment_metrics(self, shift_id: int) -> Dict[str, Any]:
        row = self._one(
            """
            SELECT
                COALESCE(SUM(CASE WHEN p.method = 'CASH' AND p.status = 'SUCCESS' THEN p.amount ELSE 0 END), 0) AS cash_sales,
                COALESCE(SUM(CASE WHEN p.method = 'VIETQR' AND p.status = 'SUCCESS' THEN p.amount ELSE 0 END), 0) AS vietqr_sales,
                COUNT(DISTINCT CASE WHEN o.payment_status = 'PAID' AND o.status != 'VOIDED' THEN o.order_id END) AS paid_orders
            FROM orders o
            LEFT JOIN payments p ON p.order_id = o.order_id
            WHERE o.shift_id = ?
            """,
            (shift_id,),
        )
        return {
            "cash_sales": float(row["cash_sales"]) if row else 0.0,
            "vietqr_sales": float(row["vietqr_sales"]) if row else 0.0,
            "paid_orders": int(row["paid_orders"]) if row else 0,
        }

    def get_close_count(self, shift_id: int) -> Optional[Dict[str, Any]]:
        return self._one("SELECT * FROM shift_close_counts WHERE shift_id=?", (shift_id,))

    def save_close_count(self, shift_id: int, count_id: str, counted_by: int,
                         actual_cash: float, expected_cash: float, note: str) -> None:
        self.conn.execute("""
            INSERT INTO shift_close_counts VALUES (?, ?, ?, ?, ?, ?)
            ON CONFLICT(shift_id) DO UPDATE SET count_id=excluded.count_id,
                counted_by=excluded.counted_by, actual_cash=excluded.actual_cash,
                expected_cash=excluded.expected_cash, note=excluded.note
        """, (shift_id, count_id, counted_by, actual_cash, expected_cash, note))

    def count_open_orders_in_shift(self, shift_id: int) -> int:
        row = self._one(
            """
            SELECT COUNT(*) AS n
            FROM orders
            WHERE shift_id = ? AND status IN ('NEW', 'PENDING', 'PREPARING', 'READY')
            """,
            (shift_id,),
        )
        return int(row["n"]) if row else 0

    def list_recent_shifts(self, limit: int = 15) -> List[Dict[str, Any]]:
        return self._all(
            """
            SELECT s.shift_id, s.status, s.opened_at, s.closed_at,
                   s.opening_cash, s.expected_cash, s.actual_cash, s.variance, s.note,
                   e1.full_name AS opened_by_name,
                   e2.full_name AS closed_by_name
            FROM shifts s
            JOIN employees e1 ON e1.employee_id = s.opened_by
            LEFT JOIN employees e2 ON e2.employee_id = s.closed_by
            ORDER BY s.shift_id DESC
            LIMIT ?
            """,
            (limit,),
        )

    def insert_open_shift(
        self, employee_id: int, opening_cash: float, note: Optional[str] = None
    ) -> int:
        now = _now()
        try:
            cur = self.conn.execute(
                """
                INSERT INTO shifts (opened_by, opened_at, opening_cash, status, note, created_at)
                VALUES (?, ?, ?, 'OPEN', ?, ?)
                """,
                (employee_id, now, opening_cash, (note or "").strip() or None, now),
            )
            return int(cur.lastrowid)
        except sqlite3.IntegrityError as exc:
            raise ShiftRepoError("SHIFT_ALREADY_OPEN", 409, detail=str(exc))

    def mark_shift_closed(
        self,
        shift_id: int,
        employee_id: int,
        expected_cash: float,
        actual_cash: float,
        variance: float,
        clean_note: str,
    ) -> int:
        now = _now()
        cur = self.conn.execute(
            """
            UPDATE shifts
            SET closed_by = ?, closed_at = ?, expected_cash = ?, actual_cash = ?,
                variance = ?, status = 'CLOSED', note = COALESCE(NULLIF(?, ''), note)
            WHERE shift_id = ? AND status = 'OPEN'
            """,
            (employee_id, now, expected_cash, actual_cash, variance, clean_note, shift_id),
        )
        return int(cur.rowcount)

    def get_shift_by_id(self, shift_id: int) -> Optional[Dict[str, Any]]:
        return self._one("SELECT * FROM shifts WHERE shift_id = ?", (shift_id,))
