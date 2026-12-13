"""SCR-04 — Thanh toán, Hóa đơn & Void (UC-06, UC-07, UC-08). Chủ quản: Hoàng."""
from __future__ import annotations

import os
from pathlib import Path
from typing import Optional

from fastapi import APIRouter, Depends, Request
from fastapi.responses import HTMLResponse, JSONResponse
from fastapi.templating import Jinja2Templates
from pydantic import BaseModel, Field

from demo.dependencies import get_checkout_service, require_role
from demo.domain.models import PaymentMethod
from demo.services.checkout_service import CheckoutError, OrderCheckoutService
from demo.services.payment_service import VietQRGatewayAPI

router = APIRouter()
templates = Jinja2Templates(directory=str(Path(__file__).resolve().parents[1] / "templates"))


class CheckoutQuoteIn(BaseModel):
    order_id: int
    version: int = Field(..., ge=1, strict=True)
    voucher_code: Optional[str] = None
    redeem_points: int = Field(default=0, ge=0)


class CheckoutIn(CheckoutQuoteIn):
    method: PaymentMethod = PaymentMethod.CASH
    cash_received: Optional[float] = Field(default=None, ge=0, strict=True, allow_inf_nan=False)
    simulate_timeout: bool = False


class VietQRCallbackIn(BaseModel):
    transaction_ref: str = Field(..., min_length=1)
    signature: str = Field(..., min_length=1)


class VietQRMockTriggerIn(BaseModel):
    transaction_ref: str = Field(..., min_length=1)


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
def list_unpaid_orders(
    svc: OrderCheckoutService = Depends(get_checkout_service),
    user=Depends(require_role("CASHIER", "MANAGER")),
):
    return svc.list_unpaid_orders()


@router.get("/api/payments/promotions")
def list_active_promotions(
    svc: OrderCheckoutService = Depends(get_checkout_service),
    user=Depends(require_role("CASHIER", "MANAGER")),
):
    return svc.list_active_promotions()


@router.get("/api/orders/paid")
def list_paid_orders(
    limit: int = 50,
    svc: OrderCheckoutService = Depends(get_checkout_service),
    user=Depends(require_role("CASHIER", "MANAGER")),
):
    return svc.list_paid_orders(limit=limit)


@router.post("/api/payments/quote")
def api_payment_quote(
    body: CheckoutQuoteIn,
    user=Depends(require_role("CASHIER", "MANAGER")),
    svc: OrderCheckoutService = Depends(get_checkout_service),
):
    try:
        return svc.quote_checkout(body.order_id, body.version, body.voucher_code, body.redeem_points)
    except CheckoutError as exc:
        return _err(exc)


@router.post("/api/payments/checkout")
def api_checkout(
    body: CheckoutIn,
    svc: OrderCheckoutService = Depends(get_checkout_service),
    user=Depends(require_role("CASHIER", "MANAGER")),
):
    try:
        return svc.checkoutOrder(
            orderId=body.order_id,
            version=body.version,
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


@router.post("/api/payments/vietqr/mock-callback")
def api_vietqr_mock_callback(
    body: VietQRMockTriggerIn,
    svc: OrderCheckoutService = Depends(get_checkout_service),
    user=Depends(require_role("CASHIER", "MANAGER")),
):
    """Trình giả lập webhook cổng VietQR phía server cho môi trường demo LAN offline (không lộ secret ra trình duyệt)."""
    if os.environ.get("CAFE_ALLOW_MOCK_VIETQR", "1") != "1":
        return JSONResponse({"error": "MOCK_DISABLED"}, status_code=404)
    sig = VietQRGatewayAPI.simulateWebhookSignature(body.transaction_ref)
    try:
        return svc.handleVietQRCallback(
            transaction_ref=body.transaction_ref,
            signature=sig,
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
