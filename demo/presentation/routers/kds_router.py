"""SCR-03 — Quầy Pha chế / Barista KDS (UC-04, UC-05). Chủ quản: Chi."""
from __future__ import annotations

from typing import Any

from fastapi import APIRouter, Depends, Request
from fastapi.responses import HTMLResponse, JSONResponse
from pydantic import BaseModel

from demo.presentation.routers.pos_router import auth, err, get_repo, templates, _u
from demo.repositories.pos_kds_repo import RepoError
from demo.services.notification_service import get_notification_service

router = APIRouter()


class StatusIn(BaseModel):
    status: str


class AvailabilityIn(BaseModel):
    is_available: bool


@router.get("/kds", response_class=HTMLResponse)
def kds_page(request: Request, user=Depends(auth("BARISTA", "MANAGER"))):
    return templates.TemplateResponse(request, "scr03_kds.html", {"user": user, "active": "kds"})


@router.get("/api/kds/queue")
def kds_queue(repo=Depends(get_repo), user=Depends(auth("BARISTA", "MANAGER"))):
    """Đơn đã PAID, FIFO theo thời điểm thanh toán, kèm size/đường/đá/topping."""
    return repo.kds_queue()


@router.patch("/api/kds/orders/{order_id}/status")
def kds_update_status(order_id: int, body: StatusIn, repo=Depends(get_repo),
                      user=Depends(auth("BARISTA", "MANAGER"))):
    try:
        res = repo.update_order_status(order_id, body.status)
    except RepoError as e:
        return err(e)
    if res["status"] == "READY":  # đã COMMIT trong repo -> mới phát sự kiện
        get_notification_service().notifyOrderReady(order_id, res["table_code"] or "Mang về")
    return res


@router.patch("/api/products/{product_id}/availability")
def product_availability(product_id: int, body: AvailabilityIn, repo=Depends(get_repo),
                         user=Depends(auth("BARISTA", "MANAGER"))):
    try:
        return repo.set_product_availability(product_id, body.is_available)
    except RepoError as e:
        return err(e)
