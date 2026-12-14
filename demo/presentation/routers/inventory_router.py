"""SCR-05 — Quản lý Thực đơn, Công thức BOM & Kho nguyên liệu (UC-09, UC-10). Chủ quản: Phú."""
from __future__ import annotations

from decimal import Decimal
from pathlib import Path
from typing import Annotated, List, Optional

from fastapi import APIRouter, Depends, Request
from fastapi.responses import HTMLResponse, JSONResponse
from fastapi.templating import Jinja2Templates
from pydantic import BaseModel, Field, StringConstraints

from demo.dependencies import get_catalog_service, require_role
from demo.domain.models import DomainError
from demo.services.catalog_service import CatalogService

router = APIRouter()
templates = Jinja2Templates(directory=str(Path(__file__).resolve().parents[1] / "templates"))


ProductText = Annotated[str, StringConstraints(strip_whitespace=True, min_length=1)]


class CategoryIn(BaseModel):
    name: ProductText
    display_order: int = 0


class ProductCreateIn(BaseModel):
    category_id: int
    sku: ProductText
    name: ProductText
    base_price: float = Field(..., ge=0, strict=True, allow_inf_nan=False)
    is_topping: bool = False
    is_available: bool = True


class ProductUpdateIn(BaseModel):
    category_id: Optional[int] = None
    sku: Optional[ProductText] = None
    name: Optional[ProductText] = None
    base_price: Optional[float] = Field(default=None, ge=0, strict=True, allow_inf_nan=False)
    is_topping: Optional[bool] = None
    is_available: Optional[bool] = None
    is_active: Optional[bool] = None


class BomLineIn(BaseModel):
    ingredient_id: int
    size_code: str = Field(..., pattern="^(S|M|L|STD)$")
    quantity_required: float = Field(..., gt=0, strict=True, allow_inf_nan=False)
    note: Optional[str] = None


class BomReplaceIn(BaseModel):
    items: List[BomLineIn]


class IngredientCreateIn(BaseModel):
    code: ProductText
    name: ProductText
    unit: str = Field(..., pattern="^(g|ml|pcs)$")
    stock_qty: float = Field(0, ge=0, strict=True, allow_inf_nan=False)
    min_threshold: float = Field(0, ge=0, strict=True, allow_inf_nan=False)


class RestockIn(BaseModel):
    ingredient_id: int
    tx_type: str = Field("RESTOCK", pattern="^(RESTOCK|ADJUST)$")
    qty: float = Field(..., strict=True, allow_inf_nan=False)
    note: str = ""


def _err(e: DomainError) -> JSONResponse:
    return JSONResponse({"error": e.code, **e.extra}, status_code=e.status)


@router.get("/inventory", response_class=HTMLResponse)
def inventory_page(request: Request, user=Depends(require_role("MANAGER"))):
    return templates.TemplateResponse(request, "scr05_menu_inventory.html", {"user": user, "active": "inventory"})


# ---------------- UC-09: Menu & BOM ----------------
@router.get("/api/menu/categories")
def list_categories(
    svc: CatalogService = Depends(get_catalog_service),
    user=Depends(require_role("MANAGER", "CASHIER", "BARISTA")),
):
    return svc.list_categories()


@router.post("/api/menu/categories", status_code=201)
def create_category(
    body: CategoryIn,
    svc: CatalogService = Depends(get_catalog_service),
    user=Depends(require_role("MANAGER")),
):
    try:
        return svc.create_category(body.name, body.display_order)
    except DomainError as e:
        return _err(e)


@router.get("/api/menu/products")
def list_products(
    svc: CatalogService = Depends(get_catalog_service),
    user=Depends(require_role("MANAGER", "CASHIER", "BARISTA")),
):
    return svc.list_products_with_bom()


@router.post("/api/menu/products", status_code=201)
def create_product(
    body: ProductCreateIn,
    svc: CatalogService = Depends(get_catalog_service),
    user=Depends(require_role("MANAGER")),
):
    try:
        return svc.create_product(
            category_id=body.category_id,
            sku=body.sku,
            name=body.name,
            base_price=body.base_price,
            is_topping=body.is_topping,
            is_available=body.is_available,
        )
    except DomainError as e:
        return _err(e)


@router.put("/api/menu/products/{product_id}")
def update_product(
    product_id: int,
    body: ProductUpdateIn,
    svc: CatalogService = Depends(get_catalog_service),
    user=Depends(require_role("MANAGER")),
):
    try:
        return svc.update_product(product_id, body.model_dump(exclude_none=True))
    except DomainError as e:
        return _err(e)


@router.put("/api/menu/products/{product_id}/bom")
def update_product_bom(
    product_id: int,
    body: BomReplaceIn,
    svc: CatalogService = Depends(get_catalog_service),
    user=Depends(require_role("MANAGER")),
):
    try:
        bom = svc.replace_product_bom(product_id, [i.model_dump() for i in body.items])
        return {"product_id": product_id, "bom": bom}
    except DomainError as e:
        return _err(e)


# ---------------- UC-10: Kho nguyên liệu & Cảnh báo tồn thấp ----------------
@router.get("/api/inventory/ingredients")
def list_ingredients(
    svc: CatalogService = Depends(get_catalog_service),
    user=Depends(require_role("MANAGER")),
):
    return svc.list_ingredients()


@router.post("/api/inventory/ingredients", status_code=201)
def create_ingredient(
    body: IngredientCreateIn,
    svc: CatalogService = Depends(get_catalog_service),
    user=Depends(require_role("MANAGER")),
):
    try:
        return svc.create_ingredient(body.code, body.name, body.unit, body.stock_qty, body.min_threshold)
    except DomainError as e:
        return _err(e)


@router.post("/api/inventory/restock")
def restock_or_adjust(
    body: RestockIn,
    svc: CatalogService = Depends(get_catalog_service),
    user=Depends(require_role("MANAGER")),
):
    try:
        return svc.restock_or_adjust(
            ingredient_id=body.ingredient_id,
            qty=Decimal(str(body.qty)),
            employee_id=int(user["employee_id"]),
            note=body.note,
            tx_type=body.tx_type,
        )
    except DomainError as e:
        return _err(e)


@router.get("/api/inventory/alerts")
def get_low_stock_alerts(
    svc: CatalogService = Depends(get_catalog_service),
    user=Depends(require_role("MANAGER")),
):
    return svc.get_alerts_and_transactions(limit=40)
