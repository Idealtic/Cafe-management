"""SCR-02 — POS Bán hàng & Sơ đồ Bàn (UC-01, UC-02, UC-03). Chủ quản: Chi."""
from __future__ import annotations

from pathlib import Path
from typing import Any, Dict, List, Optional, Union

from fastapi import APIRouter, Depends, HTTPException, Request
from fastapi.responses import HTMLResponse, JSONResponse
from fastapi.templating import Jinja2Templates
from pydantic import BaseModel, Field

from demo.dependencies import get_current_user, get_db, get_inventory_service
from demo.domain.models import OrderItemDTO
from demo.repositories.pos_kds_repo import PosKdsRepository, RepoError
from demo.services.notification_service import get_notification_service

router = APIRouter()
templates = Jinja2Templates(directory=str(Path(__file__).resolve().parents[1] / "templates"))


def _u(user: Any, key: str) -> Any:
    return user[key] if isinstance(user, dict) else getattr(user, key)


def auth(*roles: str):
    """RBAC (NFR-02): phiên hợp lệ + vai trò nằm trong `roles`."""
    def dep(user=Depends(get_current_user)):
        if _u(user, "role") not in roles:
            raise HTTPException(status_code=403, detail="FORBIDDEN")
        return user
    return dep


def get_repo(db=Depends(get_db)) -> PosKdsRepository:
    return PosKdsRepository(db)


def err(e: RepoError) -> JSONResponse:
    return JSONResponse({"error": e.code, **e.extra}, status_code=e.status)


# ---------------- schemas ----------------
class ToppingIn(BaseModel):
    product_id: int


class ItemIn(BaseModel):
    product_id: int
    size_code: str = "S"
    quantity: int = Field(1, gt=0)
    sugar_level: Union[int, str, None] = "100%"
    ice_level: Union[int, str, None] = "100%"
    note: Optional[str] = None
    toppings: List[Any] = []


class OrderIn(BaseModel):
    order_type: str = "DINE_IN"
    table_id: Optional[int] = None
    customer_id: int = 1  # C00 — khách vãng lai
    items: List[ItemIn]


class ItemsIn(BaseModel):
    items: List[ItemIn]
    customer_id: Optional[int] = None


class CancelIn(BaseModel):
    reason: str = Field(..., min_length=1)


class TransferIn(BaseModel):
    source_table_id: int
    target_table_id: int
    mode: str = "MOVE"


def _norm_items(items: List[ItemIn]) -> List[Dict[str, Any]]:
    out = []
    for it in items:
        d = it.model_dump()
        d["toppings"] = [{"product_id": int(t["product_id"] if isinstance(t, dict) else t)} for t in it.toppings]
        out.append(d)
    return out


def _to_dtos(lines: List[Dict[str, Any]]) -> List[OrderItemDTO]:
    """Chuyển dòng đơn sang OrderItemDTO (khai báo tại demo/domain/models.py)."""
    return [OrderItemDTO(product_id=l["product_id"], size_code=l["size_code"], quantity=l["quantity"],
                         toppings=[t["product_id"] for t in l["toppings"]]) for l in lines]


def _availability(inv, lines) -> Dict[str, Any]:
    r = inv.checkAvailability(_to_dtos(lines))
    missing = getattr(r, "missing_items", None)
    if missing is None:
        missing = getattr(r, "missing", [])
    ok = getattr(r, "is_available", True)
    return {"is_available": bool(ok), "missing": [m if isinstance(m, (str, int, dict)) else vars(m) for m in missing]}


def _summary(o: Dict[str, Any], availability: Dict[str, Any]) -> Dict[str, Any]:
    return {"order_id": o["order_id"], "order_code": o["order_code"], "status": o["status"],
            "payment_status": o["payment_status"], "subtotal_amount": o["subtotal_amount"],
            "final_amount": o["final_amount"], "table_id": o["table_id"], "table_code": o.get("table_code"),
            "items": o["items"], "availability": availability}


# ---------------- pages & API ----------------
@router.get("/pos", response_class=HTMLResponse)
def pos_page(request: Request, user=Depends(auth("CASHIER", "MANAGER"))):
    return templates.TemplateResponse(request, "scr02_pos.html", {"user": user, "active": "pos"})


@router.get("/api/tables")
def api_tables(repo=Depends(get_repo), user=Depends(auth("CASHIER", "MANAGER"))):
    return repo.list_tables()


@router.get("/api/pos/menu")
def api_menu(repo=Depends(get_repo), user=Depends(auth("CASHIER", "BARISTA", "MANAGER"))):
    return repo.menu()


@router.get("/api/pos/orders/{order_id}")
def api_get_order(order_id: int, repo=Depends(get_repo), user=Depends(auth("CASHIER", "MANAGER"))):
    o = repo.get_order(order_id)
    if not o:
        return JSONResponse({"error": "ORDER_NOT_FOUND"}, status_code=404)
    return o


@router.post("/api/orders")
def api_create_order(body: OrderIn, repo=Depends(get_repo), inv=Depends(get_inventory_service),
                     user=Depends(auth("CASHIER", "MANAGER"))):
    try:
        shift_id = repo.open_shift_id()
        if shift_id is None:
            raise RepoError("NO_OPEN_SHIFT", 409)
        lines = repo.validated_lines(_norm_items(body.items))
        av = _availability(inv, lines)  # UC-02: kiểm tra nguyên liệu TRƯỚC khi lưu đơn nháp
        if not av["is_available"]:
            return JSONResponse({"error": "INSUFFICIENT_STOCK", "availability": av}, status_code=409)
        o = repo.create_order(shift_id, _u(user, "employee_id"), body.customer_id, body.order_type,
                              body.table_id, lines)
        return JSONResponse(_summary(o, av), status_code=201)
    except RepoError as e:
        return err(e)


@router.put("/api/orders/{order_id}/items")
def api_update_items(order_id: int, body: ItemsIn, repo=Depends(get_repo), inv=Depends(get_inventory_service),
                     user=Depends(auth("CASHIER", "MANAGER"))):
    try:
        o = repo.get_order(order_id)
        if not o:
            raise RepoError("ORDER_NOT_FOUND", 404)
        if o["status"] != "NEW" or o["payment_status"] != "UNPAID":
            raise RepoError("ORDER_NOT_EDITABLE", 409)
        lines = repo.validated_lines(_norm_items(body.items))
        av = _availability(inv, lines)
        if not av["is_available"]:
            return JSONResponse({"error": "INSUFFICIENT_STOCK", "availability": av}, status_code=409)
        o = repo.replace_items(order_id, lines)
        if body.customer_id:
            repo.set_customer(order_id, body.customer_id)
        return _summary(o, av)
    except RepoError as e:
        return err(e)


@router.post("/api/orders/{order_id}/cancel")
def api_cancel(order_id: int, body: CancelIn, repo=Depends(get_repo), user=Depends(auth("CASHIER", "MANAGER"))):
    try:
        o = repo.cancel_order(order_id, body.reason.strip())
        return {"order_id": o["order_id"], "status": o["status"], "void_reason": o["void_reason"]}
    except RepoError as e:
        return err(e)


@router.post("/api/tables/transfer")
def api_transfer(body: TransferIn, repo=Depends(get_repo), user=Depends(auth("CASHIER", "MANAGER"))):
    try:
        return repo.transfer_tables(body.source_table_id, body.target_table_id, body.mode)
    except RepoError as e:
        return err(e)


@router.get("/api/notifications/feed")
def api_feed(since: int = 0, user=Depends(auth("CASHIER", "BARISTA", "MANAGER"))):
    """Feed sự kiện từ NotificationSubsystem (HTTP polling 3–5 s)."""
    return get_notification_service().feed(_u(user, "role"), since)
