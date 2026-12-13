"""SCR-03 — Quầy Pha chế / Barista KDS (UC-04, UC-05). Chủ quản: Chi."""
from __future__ import annotations

from pathlib import Path

from fastapi import APIRouter, Depends, Request
from fastapi.responses import HTMLResponse, JSONResponse
from fastapi.templating import Jinja2Templates
from pydantic import BaseModel

from demo.dependencies import get_pos_kds_service, require_role
from demo.domain.models import DomainError
from demo.services.pos_kds_service import PosKdsService

router = APIRouter()
templates = Jinja2Templates(directory=str(Path(__file__).resolve().parents[1] / "templates"))


class StatusIn(BaseModel):
    status: str


class AvailabilityIn(BaseModel):
    is_available: bool


def _err(e: DomainError) -> JSONResponse:
    return JSONResponse({"error": e.code, **e.extra}, status_code=e.status)


@router.get("/kds", response_class=HTMLResponse)
def kds_page(request: Request, user=Depends(require_role("BARISTA", "MANAGER"))):
    return templates.TemplateResponse(request, "scr03_kds.html", {"user": user, "active": "kds"})


@router.get("/api/kds/queue")
def kds_queue(
    svc: PosKdsService = Depends(get_pos_kds_service),
    user=Depends(require_role("BARISTA", "MANAGER")),
):
    """Đơn đã PAID, FIFO theo thời điểm thanh toán, kèm size/đường/đá/topping."""
    return svc.get_kds_queue()


@router.patch("/api/kds/orders/{order_id}/status")
def kds_update_status(
    order_id: int,
    body: StatusIn,
    svc: PosKdsService = Depends(get_pos_kds_service),
    user=Depends(require_role("BARISTA", "MANAGER")),
):
    try:
        return svc.update_kds_status(order_id, body.status)
    except DomainError as exc:
        return _err(exc)


@router.patch("/api/products/{product_id}/availability")
def product_availability(
    product_id: int,
    body: AvailabilityIn,
    svc: PosKdsService = Depends(get_pos_kds_service),
    user=Depends(require_role("BARISTA", "MANAGER")),
):
    try:
        return svc.set_product_availability(product_id, body.is_available)
    except DomainError as exc:
        return _err(exc)
