"""FastAPI IoC / Dependency Injection Container & RBAC Middleware (Lesson15c + NFR-02/06).

Cung cấp:
- get_db(): chia sẻ đúng 1 sqlite3.Connection trong suốt vòng đời 1 HTTP request (Register/Resolve/Dispose)
- hash_password(), create_session_token(), decode_session_token()
- get_current_user(), get_optional_user(), require_role(*roles)
- Providers cho 4 Subsystems (IPaymentService, IInventoryService, INotificationService, IAIAssistantService)
  và OrderCheckoutService thông qua Constructor Injection.
"""
from __future__ import annotations

import base64
import hashlib
import hmac
import json
import os
import sqlite3
from decimal import Decimal
from typing import Any, Callable, Dict, Generator, List, Optional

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
_SESSION_SECRET = os.environ.get("CAFE_SESSION_SECRET", "cafe-pos-mi3120-offline-secret-2026").encode("utf-8")


# =============================================================================
# SECURITY & RBAC (NFR-02)
# =============================================================================
def hash_password(plain: str) -> str:
    """Băm mật khẩu một chiều SHA-256 khớp database/seed_cafe.sql."""
    return hashlib.sha256(plain.encode("utf-8")).hexdigest()


def verify_password(plain: str, password_hash: str) -> bool:
    return hmac.compare_digest(hash_password(plain), password_hash)


def create_session_token(payload: Dict[str, Any]) -> str:
    raw = json.dumps(payload, separators=(",", ":"), ensure_ascii=False).encode("utf-8")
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
        return data if isinstance(data, dict) and "employee_id" in data else None
    except Exception:
        return None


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
    token = request.cookies.get(SESSION_COOKIE) or request.headers.get("X-Session-Token")
    data = decode_session_token(token)
    if not data:
        return None
    row = db.execute(
        "SELECT employee_id, username, full_name, role, is_active FROM employees WHERE employee_id = ?",
        (data["employee_id"],),
    ).fetchone()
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


class _FallbackInventoryService(IInventoryService):
    def checkAvailability(self, items: List[OrderItemDTO]) -> AvailabilityResult:
        return AvailabilityResult(is_available=True, missing_items=[])

    def deductByOrder(self, orderId: int, employeeId: int) -> List[InventoryTransaction]:
        return []

    def restockIngredient(
        self, ingredientId: int, qty: Decimal, employeeId: int, note: str
    ) -> InventoryTransaction:
        return InventoryTransaction(None, ingredientId, "RESTOCK", qty, employeeId, note=note)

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
