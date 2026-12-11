"""SCR-05 — Quản lý Thực đơn, Công thức BOM & Kho nguyên liệu (UC-09, UC-10). Chủ quản: Phú."""
from __future__ import annotations

from decimal import Decimal
from pathlib import Path
from typing import List, Optional

from fastapi import APIRouter, Depends, Request
from fastapi.responses import HTMLResponse, JSONResponse
from fastapi.templating import Jinja2Templates
from pydantic import BaseModel, Field

from demo.dependencies import get_db, get_inventory_service, get_notification_service, require_role
from demo.repositories.inventory_repo import InventoryRepoError, InventoryRepository
from demo.services.interfaces import IInventoryService, INotificationService
from demo.services.inventory_service import InventorySubsystemProxy

router = APIRouter()
templates = Jinja2Templates(directory=str(Path(__file__).resolve().parents[1] / "templates"))


class CategoryIn(BaseModel):
    name: str = Field(..., min_length=1)
    display_order: int = 0


class ProductCreateIn(BaseModel):
    category_id: int
    sku: str = Field(..., min_length=1)
    name: str = Field(..., min_length=1)
    base_price: float = Field(..., ge=0)
    is_topping: bool = False
    is_available: bool = True


class ProductUpdateIn(BaseModel):
    category_id: Optional[int] = None
    sku: Optional[str] = None
    name: Optional[str] = None
    base_price: Optional[float] = Field(default=None, ge=0)
    is_topping: Optional[bool] = None
    is_available: Optional[bool] = None
    is_active: Optional[bool] = None


class BomLineIn(BaseModel):
    ingredient_id: int
    size_code: str = Field(..., pattern="^(S|M|L|STD)$")
    quantity_required: float = Field(..., gt=0)
    note: Optional[str] = None


class BomReplaceIn(BaseModel):
    items: List[BomLineIn]


class IngredientCreateIn(BaseModel):
    code: str = Field(..., min_length=1)
    name: str = Field(..., min_length=1)
    unit: str = Field(..., pattern="^(g|ml|pcs)$")
    stock_qty: float = Field(0, ge=0)
    min_threshold: float = Field(0, ge=0)


class RestockIn(BaseModel):
    ingredient_id: int
    tx_type: str = Field("RESTOCK", pattern="^(RESTOCK|ADJUST)$")
    qty: float
    note: str = ""


def _err(e: InventoryRepoError) -> JSONResponse:
    return JSONResponse({"error": e.code, **e.extra}, status_code=e.status)


@router.get("/inventory", response_class=HTMLResponse)
def inventory_page(request: Request, user=Depends(require_role("MANAGER"))):
    return templates.TemplateResponse(request, "scr05_menu_inventory.html", {"user": user, "active": "inventory"})


# ---------------- UC-09: Menu & BOM ----------------
@router.get("/api/menu/categories")
def list_categories(db=Depends(get_db), user=Depends(require_role("MANAGER", "CASHIER", "BARISTA"))):
    return InventoryRepository(db).list_categories()


@router.post("/api/menu/categories", status_code=201)
def create_category(body: CategoryIn, db=Depends(get_db), user=Depends(require_role("MANAGER"))):
    try:
        return InventoryRepository(db).create_category(body.name, body.display_order)
    except InventoryRepoError as e:
        return _err(e)


@router.get("/api/menu/products")
def list_products(db=Depends(get_db), user=Depends(require_role("MANAGER", "CASHIER", "BARISTA"))):
    return InventoryRepository(db).list_products_with_bom()


@router.post("/api/menu/products", status_code=201)
def create_product(body: ProductCreateIn, db=Depends(get_db), user=Depends(require_role("MANAGER"))):
    try:
        return InventoryRepository(db).create_product(
            category_id=body.category_id,
            sku=body.sku,
            name=body.name,
            base_price=body.base_price,
            is_topping=body.is_topping,
            is_available=body.is_available,
        )
    except InventoryRepoError as e:
        return _err(e)


@router.put("/api/menu/products/{product_id}")
def update_product(product_id: int, body: ProductUpdateIn, db=Depends(get_db), user=Depends(require_role("MANAGER"))):
    try:
        return InventoryRepository(db).update_product(product_id, body.model_dump(exclude_none=True))
    except InventoryRepoError as e:
        return _err(e)


@router.put("/api/menu/products/{product_id}/bom")
def update_product_bom(
    product_id: int, body: BomReplaceIn, db=Depends(get_db), user=Depends(require_role("MANAGER"))
):
    try:
        bom = InventoryRepository(db).replace_product_bom(product_id, [i.model_dump() for i in body.items])
        return {"product_id": product_id, "bom": bom}
    except InventoryRepoError as e:
        return _err(e)


# ---------------- UC-10: Kho nguyên liệu & Cảnh báo tồn thấp ----------------
@router.get("/api/inventory/ingredients")
def list_ingredients(db=Depends(get_db), user=Depends(require_role("MANAGER"))):
    return InventoryRepository(db).list_ingredients()


@router.post("/api/inventory/ingredients", status_code=201)
def create_ingredient(body: IngredientCreateIn, db=Depends(get_db), user=Depends(require_role("MANAGER"))):
    try:
        return InventoryRepository(db).create_ingredient(
            body.code, body.name, body.unit, body.stock_qty, body.min_threshold
        )
    except InventoryRepoError as e:
        return _err(e)


@router.post("/api/inventory/restock")
def restock_or_adjust(
    body: RestockIn,
    inv_svc: IInventoryService = Depends(get_inventory_service),
    noti_svc: INotificationService = Depends(get_notification_service),
    user=Depends(require_role("MANAGER")),
):
    try:
        if isinstance(inv_svc, InventorySubsystemProxy):
            tx = inv_svc.restockIngredient(
                ingredientId=body.ingredient_id,
                qty=Decimal(str(body.qty)),
                employeeId=int(user["employee_id"]),
                note=body.note,
                tx_type=body.tx_type,
            )
        else:
            tx = inv_svc.restockIngredient(
                ingredientId=body.ingredient_id,
                qty=Decimal(str(body.qty)),
                employeeId=int(user["employee_id"]),
                note=body.note,
            )
        alerts = inv_svc.getLowStockAlerts()
        if alerts:
            noti_svc.alertLowStock(alerts)
        return {
            "tx_id": tx.tx_id,
            "ingredient_id": tx.ingredient_id,
            "tx_type": tx.tx_type,
            "qty_change": float(tx.qty_change),
            "note": tx.note,
            "low_stock_count": len(alerts),
        }
    except InventoryRepoError as e:
        return _err(e)


@router.get("/api/inventory/alerts")
def get_low_stock_alerts(
    inv_svc: IInventoryService = Depends(get_inventory_service),
    db=Depends(get_db),
    user=Depends(require_role("MANAGER")),
):
    alerts = inv_svc.getLowStockAlerts()
    return {
        "alerts": [vars(a) for a in alerts],
        "transactions": InventoryRepository(db).list_transactions(limit=40),
    }
