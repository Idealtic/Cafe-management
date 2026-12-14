"""AuthShiftService (Tầng Application Service — UC-11 & Xác thực RBAC).

Điều phối luồng đăng nhập, mở ca và đóng ca đối soát quỹ với giao dịch BEGIN IMMEDIATE,
chặn đóng ca khi còn đơn mở (NEW/PENDING/PREPARING/READY) và ngăn mở 2 ca OPEN song song.
"""
from __future__ import annotations

import math
import sqlite3
from uuid import uuid4
from typing import Any, Callable, Dict, Optional

from demo.domain.models import DomainError, compute_shift_reconciliation
from demo.repositories.shift_repo import ShiftRepoError, ShiftRepository


class AuthShiftService:
    def __init__(
        self,
        conn: sqlite3.Connection,
        repo: ShiftRepository,
        password_verifier: Callable[[str, str], bool],
        token_creator: Callable[[Dict[str, Any]], str],
        token_revoker: Callable[[Optional[str]], None],
    ):
        self.conn = conn
        self.repo = repo
        self._verify_password = password_verifier
        self._create_token = token_creator
        self._revoke_token = token_revoker

    def _begin_immediate(self) -> None:
        if self.conn.in_transaction:
            self.conn.commit()
        try:
            self.conn.execute("BEGIN IMMEDIATE")
        except sqlite3.OperationalError as exc:
            if getattr(exc, "sqlite_errorcode", 0) & 255 in (sqlite3.SQLITE_BUSY, sqlite3.SQLITE_LOCKED):
                raise DomainError("DATABASE_BUSY", 503) from exc
            raise

    def _safe_rollback(self) -> None:
        if self.conn.in_transaction:
            self.conn.rollback()

    def login(self, username: str, password: str) -> Dict[str, Any]:
        emp = self.repo.find_employee_by_username(username)
        if not emp or not emp["is_active"] or not self._verify_password(password, emp["password_hash"]):
            raise DomainError("INVALID_CREDENTIALS", 401, detail="Sai tài khoản hoặc mật khẩu.")
        user_payload = {
            "employee_id": int(emp["employee_id"]),
            "username": emp["username"],
            "full_name": emp["full_name"],
            "role": emp["role"],
        }
        token = self._create_token(user_payload)
        return {"user": user_payload, "token": token}

    def logout(self, token: Optional[str]) -> None:
        self._revoke_token(token)

    def get_current_open_shift(self, include_financials: bool = True) -> Optional[Dict[str, Any]]:
        shift = self.repo.get_open_shift_raw()
        if not shift:
            return None
        if not include_financials:
            return {
                "shift_id": shift["shift_id"],
                "status": shift["status"],
                "opened_at": shift["opened_at"],
                "opened_by_name": shift["opened_by_name"],
            }
        metrics = self.repo.get_shift_payment_metrics(int(shift["shift_id"]))
        recon = compute_shift_reconciliation(
            float(shift["opening_cash"]), metrics["cash_sales"], metrics["cash_sales"]
        )
        shift.update(metrics)
        shift["expected_cash"] = recon["expected_cash"]
        shift["close_count"] = self.repo.get_close_count(int(shift["shift_id"]))
        return shift

    def get_shift_dashboard(self, limit: int = 12, include_financials: bool = True) -> Dict[str, Any]:
        if not include_financials:
            return {
                "current_shift": self.get_current_open_shift(include_financials=False),
                "recent_shifts": [],
            }
        return {
            "current_shift": self.get_current_open_shift(include_financials=True),
            "recent_shifts": self.repo.list_recent_shifts(limit=limit),
        }

    def open_shift(self, employee_id: int, opening_cash: float, note: Optional[str] = None) -> Dict[str, Any]:
        if (
            isinstance(opening_cash, bool)
            or not isinstance(opening_cash, (int, float))
            or not math.isfinite(opening_cash)
            or opening_cash < 0
        ):
            raise DomainError("INVALID_OPENING_CASH", 422, detail="Tiền quỹ đầu ca phải là số hữu hạn không âm.")
        self._begin_immediate()
        try:
            existing = self.repo.get_open_shift_raw()
            if existing is not None:
                raise DomainError("SHIFT_ALREADY_OPEN", 409, shift_id=existing["shift_id"])
            shift_id = self.repo.insert_open_shift(employee_id, opening_cash, note)
            self.conn.commit()
        except ShiftRepoError as exc:
            self._safe_rollback()
            raise DomainError(exc.code, exc.status, **exc.extra)
        except DomainError:
            self._safe_rollback()
            raise
        except Exception:
            self._safe_rollback()
            raise
        return self.get_current_open_shift() or {"shift_id": shift_id, "status": "OPEN"}

    def close_shift(
        self, employee_id: int, shift_id: int, actual_cash: Optional[float] = None,
        note: Optional[str] = None, approval_id: Optional[str] = None,
    ) -> Dict[str, Any]:
        if approval_id is None and (
            actual_cash is None
            or isinstance(actual_cash, bool)
            or not isinstance(actual_cash, (int, float))
            or not math.isfinite(actual_cash)
            or actual_cash < 0
        ):
            raise DomainError("INVALID_ACTUAL_CASH", 422, detail="Phải nhập số tiền thực tế kiểm đếm hữu hạn không âm.")
        self._begin_immediate()
        try:
            current = self.repo.get_open_shift_raw()
            if current is None:
                raise DomainError("NO_OPEN_SHIFT", 409, detail="Không có ca nào đang mở.")
            if shift_id != current["shift_id"]:
                raise DomainError("SHIFT_CHANGED", 409, detail="Ca đang mở đã đổi. Vui lòng tải lại.")

            open_orders = self.repo.count_open_orders_in_shift(shift_id)
            if open_orders > 0:
                raise DomainError(
                    "OPEN_ORDERS_REMAIN",
                    409,
                    open_orders=open_orders,
                    detail=f"Còn {open_orders} đơn hàng đang mở (chờ thanh toán hoặc đang pha chế KDS). Vui lòng hoàn tất hoặc hủy trước khi đóng ca.",
                )

            metrics = self.repo.get_shift_payment_metrics(shift_id)
            count = self.repo.get_close_count(shift_id)
            if approval_id is not None:
                if not count or count["count_id"] != approval_id:
                    raise DomainError("CLOSE_COUNT_CHANGED", 409, detail="Biên bản đã đổi. Vui lòng tải lại.")
                actual_cash, note = count["actual_cash"], count["note"]

            recon = compute_shift_reconciliation(
                float(current["opening_cash"]), metrics["cash_sales"], actual_cash
            )
            expected_cash = recon["expected_cash"]
            variance = recon["variance"]
            if not math.isfinite(expected_cash) or not math.isfinite(variance):
                raise DomainError("INVALID_ACTUAL_CASH", 422, detail="Giá trị đối soát quỹ không hợp lệ.")
            clean_note = (note or "").strip()
            if (variance != 0 or count) and not clean_note:
                raise DomainError(
                    "VARIANCE_NOTE_REQUIRED",
                    422,
                    expected_cash=expected_cash,
                    variance=variance,
                    detail="Phát hiện lệch quỹ — bắt buộc nhập giải trình vào ghi chú.",
                )
            if approval_id is not None and count["expected_cash"] != expected_cash:
                raise DomainError("CLOSE_COUNT_CHANGED", 409, detail="Quỹ lý thuyết đã đổi. Vui lòng kiểm đếm lại.")
            if approval_id is None:
                self.repo.save_close_count(shift_id, uuid4().hex, employee_id, actual_cash, expected_cash, clean_note)
                if variance != 0 or count:
                    self.conn.commit()
                    return {"shift_id": shift_id, "status": "AWAITING_APPROVAL", "variance": variance}
            if self.repo.mark_shift_closed(
                shift_id, employee_id, expected_cash, actual_cash, variance, clean_note
            ) != 1:
                raise DomainError("NO_OPEN_SHIFT", 409)
            self.conn.commit()
            closed = self.repo.get_shift_by_id(shift_id)
            return closed or {"shift_id": shift_id, "status": "CLOSED", "variance": variance}
        except DomainError:
            self._safe_rollback()
            raise
        except Exception:
            self._safe_rollback()
            raise
