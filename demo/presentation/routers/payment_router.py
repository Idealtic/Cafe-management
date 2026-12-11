"""SCR-04 — Thanh toán, Hóa đơn & Void (UC-06, UC-07, UC-08). Chủ quản: Hoàng."""
from __future__ import annotations

from pathlib import Path
from typing import Optional

from fastapi import APIRouter, Depends, Request
from fastapi.responses import HTMLResponse, JSONResponse
from fastapi.templating import Jinja2Templates
from pydantic import BaseModel, Field

from demo.dependencies import get_checkout_service, get_db, require_role
from demo.domain.models import PaymentMethod
from demo.repositories.payment_repo import PaymentRepository
from demo.services.checkout_service import CheckoutError, OrderCheckoutService

router = APIRouter()
templates = Jinja2Templates(directory=str(Path(__file__).resolve().parents[1] / "templates"))


class CheckoutIn(BaseModel):
    order_id: int
    method: PaymentMethod = PaymentMethod.CASH
    cash_received: Optional[float] = Field(default=None, ge=0)
    voucher_code: Optional[str] = None
    redeem_points: int = Field(default=0, ge=0)
    simulate_timeout: bool = False


class VietQRCallbackIn(BaseModel):
    transaction_ref: str = Field(..., min_length=1)
    signature: str = Field(..., min_length=1)


class VoidIn(BaseModel):
    reason: str = Field(..., min_length=1)


def _err(e: CheckoutError) -> JSONResponse:
    return JSONResponse({"error": e.code, **e.extra}, status_code=e.status)


@router.get("/payment", response_class=HTMLResponse)
def payment_page(
    request: Request,
    order_id: Optional[int] = None,
    user=Depends(require_role("CASHIER", "MANAGER")),
):
    return templates.TemplateResponse(
        request,
        "scr04_payment.html",
        {"user": user, "active": "payment", "initial_order_id": order_id},
    )


@router.get("/api/orders/unpaid")
def list_unpaid_orders(db=Depends(get_db), user=Depends(require_role("CASHIER", "MANAGER"))):
    return PaymentRepository(db).list_unpaid_orders()


@router.get("/api/payments/promotions")
def list_active_promotions(db=Depends(get_db), user=Depends(require_role("CASHIER", "MANAGER"))):
    return PaymentRepository(db).list_active_promotions()


@router.get("/api/orders/paid")
def list_paid_orders(limit: int = 50, db=Depends(get_db), user=Depends(require_role("CASHIER", "MANAGER"))):
    return PaymentRepository(db).list_paid_orders(limit=limit)


@router.post("/api/payments/checkout")
def api_checkout(
    body: CheckoutIn,
    svc: OrderCheckoutService = Depends(get_checkout_service),
    user=Depends(require_role("CASHIER", "MANAGER")),
):
    try:
        return svc.checkoutOrder(
            orderId=body.order_id,
            method=body.method,
            employeeId=int(user["employee_id"]),
            cash_received=body.cash_received,
            voucher_code=body.voucher_code,
            redeem_points=body.redeem_points,
            simulate_timeout=body.simulate_timeout,
        )
    except CheckoutError as exc:
        return _err(exc)


@router.post("/api/payments/vietqr/callback")
def api_vietqr_callback(
    body: VietQRCallbackIn,
    svc: OrderCheckoutService = Depends(get_checkout_service),
    user=Depends(require_role("CASHIER", "MANAGER")),
):
    try:
        return svc.handleVietQRCallback(
            transaction_ref=body.transaction_ref,
            signature=body.signature,
            employeeId=int(user["employee_id"]),
        )
    except CheckoutError as exc:
        return _err(exc)


@router.post("/api/orders/{order_id}/void")
def api_void_order(
    order_id: int,
    body: VoidIn,
    svc: OrderCheckoutService = Depends(get_checkout_service),
    user=Depends(require_role("MANAGER")),
):
    try:
        return svc.voidPaidOrder(orderId=order_id, managerId=int(user["employee_id"]), reason=body.reason)
    except CheckoutError as exc:
        return _err(exc)
