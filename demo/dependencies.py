"""FastAPI IoC / Dependency Injection Container & RBAC Middleware (Lesson15c + NFR-02/06).

Cung cấp:
- get_db(): chia sẻ đúng 1 sqlite3.Connection trong suốt vòng đời 1 HTTP request (Register/Resolve/Dispose)
- hash_password(), verify_password(), create_session_token(), decode_session_token(), revoke_session_token()
- get_current_user(), get_optional_user(), require_role(*roles)
- Providers cho 4 Subsystems (IPaymentService, IInventoryService, INotificationService, IAIAssistantService)
  và toàn bộ Application Services (OrderCheckoutService, AuthShiftService, PosKdsService,
  CatalogService, CustomerService, ReportService) thông qua Constructor Injection.
"""
from __future__ import annotations

import base64
import hashlib
import hmac
import json
import os
import secrets
import sqlite3
import threading
import time
from decimal import Decimal
from typing import Any, Callable, Dict, Generator, List, Optional
from uuid import uuid4

from fastapi import Depends, HTTPException, Request

from demo.db.connection import get_connection, get_readonly_connection
from demo.domain.models import (
    AvailabilityResult,
    InventoryTransaction,
    LowStockAlertDTO,
    OrderItemDTO,
)
from demo.services.interfaces import (
    IAIAssistantService,
    IInventoryService,
    INotificationService,
    IPaymentService,
)

SESSION_COOKIE = "cafe_session"
SESSION_TTL_SECONDS = int(os.environ.get("CAFE_SESSION_TTL_SECONDS", "43200"))
_PBKDF2_ITERATIONS = 200_000


def _load_session_secret() -> bytes:
    env_secret = os.environ.get("CAFE_SESSION_SECRET", "").strip()
    if env_secret:
        return env_secret.encode("utf-8")
    return secrets.token_bytes(32)


_SESSION_SECRET: bytes = _load_session_secret()
_REVOKED_TOKENS: Dict[str, float] = {}
_REVOKED_LOCK = threading.Lock()


# =============================================================================
# SECURITY & RBAC (NFR-02)
# =============================================================================
def hash_password(
    plain: str,
    *,
    salt: Optional[bytes] = None,
    iterations: int = _PBKDF2_ITERATIONS,
) -> str:
    """Băm mật khẩu PBKDF2-HMAC-SHA256 kèm salt ngẫu nhiên 16 byte."""
    salt_bytes = salt if salt is not None else secrets.token_bytes(16)
    dk = hashlib.pbkdf2_hmac("sha256", plain.encode("utf-8"), salt_bytes, iterations)
    return f"pbkdf2_sha256${iterations}${salt_bytes.hex()}${dk.hex()}"


def verify_password(plain: str, password_hash: str) -> bool:
    try:
        algo, iter_str, salt_hex, dk_hex = password_hash.split("$", 3)
        if algo != "pbkdf2_sha256":
            return False
        iterations = int(iter_str)
        salt_bytes = bytes.fromhex(salt_hex)
        expected_dk = bytes.fromhex(dk_hex)
    except Exception:
        return False
    actual_dk = hashlib.pbkdf2_hmac("sha256", plain.encode("utf-8"), salt_bytes, iterations)
    return hmac.compare_digest(actual_dk, expected_dk)


def _prune_revoked_locked(now: float) -> None:
    expired = [jti for jti, exp in _REVOKED_TOKENS.items() if exp <= now]
    for jti in expired:
        _REVOKED_TOKENS.pop(jti, None)


def create_session_token(payload: Dict[str, Any], ttl_seconds: int = SESSION_TTL_SECONDS) -> str:
    now = time.time()
    token_payload = dict(payload)
    token_payload["iat"] = int(now)
    token_payload["exp"] = int(now) + int(ttl_seconds)
    token_payload["jti"] = uuid4().hex
    raw = json.dumps(token_payload, separators=(",", ":"), ensure_ascii=False).encode("utf-8")
    b64 = base64.urlsafe_b64encode(raw).decode("ascii")
    sig = hmac.new(_SESSION_SECRET, b64.encode("ascii"), hashlib.sha256).hexdigest()
    return f"{b64}.{sig}"


def decode_session_token(token: Optional[str]) -> Optional[Dict[str, Any]]:
    if not token or "." not in token:
        return None
    b64, sig = token.rsplit(".", 1)
    expected = hmac.new(_SESSION_SECRET, b64.encode("ascii"), hashlib.sha256).hexdigest()
    if not hmac.compare_digest(sig, expected):
        return None
    try:
        raw = base64.urlsafe_b64decode(b64.encode("ascii"))
        data = json.loads(raw.decode("utf-8"))
    except Exception:
        return None
    if not isinstance(data, dict) or "employee_id" not in data or "exp" not in data or "jti" not in data:
        return None
    now = time.time()
    try:
        exp = float(data["exp"])
    except (TypeError, ValueError):
        return None
    if exp <= now:
        return None
    with _REVOKED_LOCK:
        _prune_revoked_locked(now)
        if str(data["jti"]) in _REVOKED_TOKENS:
            return None
    return data


def revoke_session_token(token: Optional[str]) -> None:
    data = decode_session_token(token)
    if not data:
        return
    with _REVOKED_LOCK:
        _prune_revoked_locked(time.time())
        _REVOKED_TOKENS[str(data["jti"])] = float(data["exp"])


def extract_request_token(request: Request) -> Optional[str]:
    return request.cookies.get(SESSION_COOKIE) or request.headers.get("X-Session-Token")


# =============================================================================
# REQUEST-SCOPED DATABASE CONNECTION (DI Lifecycle: Register -> Resolve -> Dispose)
# =============================================================================
def get_db() -> Generator[sqlite3.Connection, None, None]:
    conn = get_connection()
    try:
        yield conn
    finally:
        conn.close()


def get_optional_user(request: Request, db: sqlite3.Connection = Depends(get_db)) -> Optional[Dict[str, Any]]:
    from demo.repositories.shift_repo import ShiftRepository

    token = extract_request_token(request)
    data = decode_session_token(token)
    if not data:
        return None
    row = ShiftRepository(db).find_active_employee_by_id(int(data["employee_id"]))
    if row is None or not row["is_active"]:
        return None
    return {
        "employee_id": row["employee_id"],
        "username": row["username"],
        "full_name": row["full_name"],
        "role": row["role"],
    }


def get_current_user(request: Request, user: Optional[Dict[str, Any]] = Depends(get_optional_user)) -> Dict[str, Any]:
    if user is not None:
        return user
    if request.url.path.startswith("/api/"):
        raise HTTPException(status_code=401, detail="UNAUTHORIZED")
    raise HTTPException(status_code=303, detail="LOGIN_REQUIRED", headers={"Location": "/shifts"})


def require_role(*roles: str) -> Callable:
    """RBAC Dependency (NFR-02): bắt buộc đã đăng nhập và có role hợp lệ."""

    def _dep(user: Dict[str, Any] = Depends(get_current_user)) -> Dict[str, Any]:
        if user["role"] not in roles:
            raise HTTPException(status_code=403, detail="FORBIDDEN")
        return user

    return _dep


# =============================================================================
# FALLBACK NO-OP STUBS (chỉ dùng khi nhánh phân hệ tương ứng chưa merge)
# =============================================================================
class _NoOpNotificationService(INotificationService):
    def notifyBaristaNewOrder(self, orderId: int, tableCode: str, items: List[OrderItemDTO]) -> None:
        return None

    def notifyOrderReady(self, orderId: int, tableCode: str) -> None:
        return None

    def alertLowStock(self, alerts: List[LowStockAlertDTO]) -> None:
        return None

    def feed(self, role: str, since: int = 0) -> Dict[str, Any]:
        return {"events": [], "last_id": since}


class _FallbackInventoryService(IInventoryService):
    def checkAvailability(self, items: List[OrderItemDTO]) -> AvailabilityResult:
        return AvailabilityResult(is_available=True, missing_items=[])

    def deductByOrder(self, orderId: int, employeeId: int) -> List[InventoryTransaction]:
        return []

    def restockIngredient(
        self,
        ingredientId: int,
        qty: Decimal,
        employeeId: int,
        note: str,
        tx_type: str = "RESTOCK",
    ) -> InventoryTransaction:
        return InventoryTransaction(None, ingredientId, tx_type, qty, employeeId, note=note)

    def refundByVoidOrder(self, orderId: int, employeeId: int) -> List[InventoryTransaction]:
        return []

    def getLowStockAlerts(self) -> List[LowStockAlertDTO]:
        return []


# =============================================================================
# SUBSYSTEM & SERVICE PROVIDERS (DI — Constructor Injection)
# =============================================================================
def get_notification_service() -> INotificationService:
    try:
        from demo.services.notification_service import get_notification_service as _get_real

        return _get_real()
    except ImportError:
        return _NoOpNotificationService()


def get_inventory_service(db: sqlite3.Connection = Depends(get_db)) -> IInventoryService:
    try:
        from demo.repositories.inventory_repo import InventoryRepository
        from demo.services.inventory_service import InventorySubsystemProxy, RecipeCalculator

        return InventorySubsystemProxy(repo=InventoryRepository(db), calculator=RecipeCalculator())
    except ImportError:
        return _FallbackInventoryService()


def get_payment_service(db: sqlite3.Connection = Depends(get_db)) -> IPaymentService:
    from demo.repositories.payment_repo import PaymentRepository
    from demo.services.payment_service import (
        DiscountRuleFactory,
        PaymentProcessorFactory,
        PaymentSubsystemProxy,
    )

    return PaymentSubsystemProxy(
        repo=PaymentRepository(db),
        processor_factory=PaymentProcessorFactory(),
        discount_factory=DiscountRuleFactory(),
    )


def get_checkout_service(
    db: sqlite3.Connection = Depends(get_db),
    payment_svc: IPaymentService = Depends(get_payment_service),
    inventory_svc: IInventoryService = Depends(get_inventory_service),
    notification_svc: INotificationService = Depends(get_notification_service),
):
    from demo.repositories.payment_repo import PaymentRepository
    from demo.services.checkout_service import OrderCheckoutService

    return OrderCheckoutService(
        conn=db,
        payment_repo=PaymentRepository(db),
        payment_svc=payment_svc,
        inventory_svc=inventory_svc,
        notification_svc=notification_svc,
    )


def get_auth_shift_service(db: sqlite3.Connection = Depends(get_db)):
    from demo.repositories.shift_repo import ShiftRepository
    from demo.services.auth_shift_service import AuthShiftService

    return AuthShiftService(
        conn=db,
        repo=ShiftRepository(db),
        password_verifier=verify_password,
        token_creator=create_session_token,
        token_revoker=revoke_session_token,
    )


def get_pos_kds_service(
    db: sqlite3.Connection = Depends(get_db),
    inventory_svc: IInventoryService = Depends(get_inventory_service),
    notification_svc: INotificationService = Depends(get_notification_service),
):
    from demo.repositories.pos_kds_repo import PosKdsRepository
    from demo.services.pos_kds_service import PosKdsService

    return PosKdsService(
        conn=db,
        repo=PosKdsRepository(db),
        inventory_svc=inventory_svc,
        notification_svc=notification_svc,
    )


def get_catalog_service(
    db: sqlite3.Connection = Depends(get_db),
    inventory_svc: IInventoryService = Depends(get_inventory_service),
    notification_svc: INotificationService = Depends(get_notification_service),
):
    from demo.repositories.inventory_repo import InventoryRepository
    from demo.services.catalog_service import CatalogService

    return CatalogService(
        repo=InventoryRepository(db),
        inventory_svc=inventory_svc,
        notification_svc=notification_svc,
    )


def get_customer_service(db: sqlite3.Connection = Depends(get_db)):
    from demo.repositories.customer_repo import CustomerRepository
    from demo.services.customer_service import CustomerService

    return CustomerService(repo=CustomerRepository(db))


def get_report_service(db: sqlite3.Connection = Depends(get_db)):
    from demo.repositories.report_repo import ReportRepository
    from demo.services.report_service import ReportService

    return ReportService(repo=ReportRepository(db))


def get_ai_service() -> Generator[IAIAssistantService, None, None]:
    """Tạo AIAssistantProxy dùng riêng kết nối SQLite CHỈ ĐỌC (Read-only, NFR-02)."""
    from demo.repositories.readonly_analytics_repo import ReadOnlyAnalyticsRepository
    from demo.services.ai_assistant_service import AIAssistantProxy, LLMProviderFactory

    ro_conn = get_readonly_connection()
    try:
        repo = ReadOnlyAnalyticsRepository(ro_conn)
        yield AIAssistantProxy(analytics_repo=repo, llm_factory=LLMProviderFactory())
    finally:
        ro_conn.close()
