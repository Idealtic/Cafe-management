"""SCR-02 — POS Bán hàng & Sơ đồ Bàn (UC-01, UC-02, UC-03). Chủ quản: Chi."""
from __future__ import annotations

from pathlib import Path
from typing import Annotated, Any, Dict, List, Literal, Optional, Union

from fastapi import APIRouter, Depends, Request
from fastapi.responses import HTMLResponse, JSONResponse
from fastapi.templating import Jinja2Templates
from pydantic import BaseModel, Field

from demo.dependencies import get_pos_kds_service, require_role
from demo.domain.models import DomainError, OrderType
from demo.services.pos_kds_service import PosKdsService

router = APIRouter()
templates = Jinja2Templates(directory=str(Path(__file__).resolve().parents[1] / "templates"))


def _err(e: DomainError) -> JSONResponse:
    return JSONResponse({"error": e.code, **e.extra}, status_code=e.status)


# ---------------- schemas ----------------
ProductId = Annotated[int, Field(strict=True, gt=0)]


class ToppingIn(BaseModel):
    product_id: ProductId


class ItemIn(BaseModel):
    product_id: int
    size_code: str = "S"
    quantity: int = Field(1, gt=0)
    sugar_level: Union[int, str, None] = "100%"
    ice_level: Union[int, str, None] = "100%"
    note: Optional[str] = None
    toppings: List[ProductId | ToppingIn] = Field(default_factory=list)


class OrderIn(BaseModel):
    request_id: Optional[str] = Field(None, min_length=1, max_length=100)
    order_type: OrderType = OrderType.DINE_IN
    table_id: Optional[int] = None
    customer_id: int = 1  # C00 — khách vãng lai
    items: List[ItemIn]


class ItemsIn(BaseModel):
    version: int = Field(..., ge=1)
    items: List[ItemIn]
    customer_id: Optional[int] = None


class CancelIn(BaseModel):
    reason: str = Field(..., min_length=1)


class TransferIn(BaseModel):
    source_table_id: int
    target_table_id: int
    mode: Literal["MOVE", "MERGE"] = "MOVE"


def _norm_items(items: List[ItemIn]) -> List[Dict[str, Any]]:
    out = []
    for it in items:
        d = it.model_dump()
        d["toppings"] = [
            {"product_id": t.product_id if isinstance(t, ToppingIn) else t}
            for t in it.toppings
        ]
        out.append(d)
    return out


# ---------------- pages & API ----------------
@router.get("/pos", response_class=HTMLResponse)
def pos_page(request: Request, user=Depends(require_role("CASHIER", "MANAGER"))):
    return templates.TemplateResponse(request, "scr02_pos.html", {"user": user, "active": "pos"})


@router.get("/api/tables")
def api_tables(
    svc: PosKdsService = Depends(get_pos_kds_service),
    user=Depends(require_role("CASHIER", "MANAGER")),
):
    return svc.list_tables()


@router.get("/api/pos/menu")
def api_menu(
    svc: PosKdsService = Depends(get_pos_kds_service),
    user=Depends(require_role("CASHIER", "BARISTA", "MANAGER")),
):
    return svc.get_menu()


@router.get("/api/pos/orders/{order_id}")
def api_get_order(
    order_id: int,
    svc: PosKdsService = Depends(get_pos_kds_service),
    user=Depends(require_role("CASHIER", "MANAGER")),
):
    try:
        return svc.get_order(order_id)
    except DomainError as exc:
        return _err(exc)


@router.post("/api/orders")
def api_create_order(
    body: OrderIn,
    svc: PosKdsService = Depends(get_pos_kds_service),
    user=Depends(require_role("CASHIER", "MANAGER")),
):
    try:
        res = svc.create_order(
            employee_id=int(user["employee_id"]),
            customer_id=body.customer_id,
            order_type=body.order_type.value,
            table_id=body.table_id,
            items=_norm_items(body.items),
            request_id=body.request_id,
        )
        return JSONResponse(res, status_code=201)
    except DomainError as exc:
        return _err(exc)


@router.put("/api/orders/{order_id}/items")
def api_update_items(
    order_id: int,
    body: ItemsIn,
    svc: PosKdsService = Depends(get_pos_kds_service),
    user=Depends(require_role("CASHIER", "MANAGER")),
):
    try:
        return svc.update_order_items(
            order_id=order_id,
            items=_norm_items(body.items),
            version=body.version,
            customer_id=body.customer_id,
        )
    except DomainError as exc:
        return _err(exc)


@router.post("/api/orders/{order_id}/cancel")
def api_cancel(
    order_id: int,
    body: CancelIn,
    svc: PosKdsService = Depends(get_pos_kds_service),
    user=Depends(require_role("CASHIER", "MANAGER")),
):
    try:
        return svc.cancel_order(order_id, body.reason)
    except DomainError as exc:
        return _err(exc)


@router.post("/api/tables/transfer")
def api_transfer(
    body: TransferIn,
    svc: PosKdsService = Depends(get_pos_kds_service),
    user=Depends(require_role("CASHIER", "MANAGER")),
):
    try:
        return svc.transfer_tables(body.source_table_id, body.target_table_id, body.mode)
    except DomainError as exc:
        return _err(exc)


@router.get("/api/notifications/feed")
def api_feed(
    since: int = 0,
    svc: PosKdsService = Depends(get_pos_kds_service),
    user=Depends(require_role("CASHIER", "BARISTA", "MANAGER")),
):
    """Feed sự kiện từ NotificationSubsystem (HTTP polling 3–5 s)."""
    return svc.get_notifications_feed(user["role"], since)
