"""ShiftRepository (Sơn — M5): Đăng nhập, Mở ca, Đóng ca & Đối soát quỹ tiền mặt (UC-11)."""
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

    def _compute_expected_cash(self, shift_id: int, opening_cash: float) -> Dict[str, float]:
        row = self._one(
            """
            SELECT
                COALESCE(SUM(CASE WHEN p.method = 'CASH' AND p.status = 'SUCCESS' THEN p.amount ELSE 0 END), 0) AS cash_in,
                COALESCE(SUM(CASE WHEN p.method = 'VIETQR' AND p.status = 'SUCCESS' THEN p.amount ELSE 0 END), 0) AS qr_in,
                COUNT(DISTINCT CASE WHEN o.payment_status = 'PAID' AND o.status != 'VOIDED' THEN o.order_id END) AS paid_count
            FROM orders o
            LEFT JOIN payments p ON p.order_id = o.order_id
            WHERE o.shift_id = ?
            """,
            (shift_id,),
        )
        cash_in = float(row["cash_in"]) if row else 0.0
        qr_in = float(row["qr_in"]) if row else 0.0
        paid_count = int(row["paid_count"]) if row else 0
        expected_cash = round(float(opening_cash) + cash_in, 2)
        return {
            "cash_sales": cash_in,
            "vietqr_sales": qr_in,
            "paid_orders": paid_count,
            "expected_cash": expected_cash,
        }

    def get_current_open_shift(self) -> Optional[Dict[str, Any]]:
        shift = self._one(
            """
            SELECT s.*, e.full_name AS opened_by_name
            FROM shifts s
            JOIN employees e ON e.employee_id = s.opened_by
            WHERE s.status = 'OPEN'
            ORDER BY s.shift_id DESC
            LIMIT 1
            """
        )
        if not shift:
            return None
        metrics = self._compute_expected_cash(int(shift["shift_id"]), float(shift["opening_cash"]))
        shift.update(metrics)
        return shift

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

    def open_shift(self, employee_id: int, opening_cash: float, note: Optional[str] = None) -> Dict[str, Any]:
        if opening_cash < 0:
            raise ShiftRepoError("INVALID_OPENING_CASH", 422)
        existing = self.get_current_open_shift()
        if existing is not None:
            raise ShiftRepoError("SHIFT_ALREADY_OPEN", 409, shift_id=existing["shift_id"])
        now = _now()
        with self.conn:
            cur = self.conn.execute(
                """
                INSERT INTO shifts (opened_by, opened_at, opening_cash, status, note, created_at)
                VALUES (?, ?, ?, 'OPEN', ?, ?)
                """,
                (employee_id, now, opening_cash, (note or "").strip() or None, now),
            )
            shift_id = int(cur.lastrowid)
        return self.get_current_open_shift() or {"shift_id": shift_id, "status": "OPEN"}

    def close_shift(
        self, employee_id: int, actual_cash: float, note: Optional[str] = None
    ) -> Dict[str, Any]:
        if actual_cash < 0:
            raise ShiftRepoError("INVALID_ACTUAL_CASH", 422)
        current = self.get_current_open_shift()
        if current is None:
            raise ShiftRepoError("NO_OPEN_SHIFT", 409)
        shift_id = int(current["shift_id"])
        expected_cash = float(current["expected_cash"])
        variance = round(float(actual_cash) - expected_cash, 2)
        clean_note = (note or "").strip()
        if variance != 0 and not clean_note:
            raise ShiftRepoError(
                "VARIANCE_NOTE_REQUIRED",
                422,
                expected_cash=expected_cash,
                variance=variance,
                detail="Phát hiện lệch quỹ — bắt buộc nhập giải trình vào ghi chú.",
            )
        now = _now()
        with self.conn:
            self.conn.execute(
                """
                UPDATE shifts
                SET closed_by = ?, closed_at = ?, expected_cash = ?, actual_cash = ?,
                    variance = ?, status = 'CLOSED', note = COALESCE(NULLIF(?, ''), note)
                WHERE shift_id = ? AND status = 'OPEN'
                """,
                (employee_id, now, expected_cash, actual_cash, variance, clean_note, shift_id),
            )
        closed = self._one("SELECT * FROM shifts WHERE shift_id = ?", (shift_id,))
        return closed
