"""Customers Router (UC-13 — Tra cứu & Đăng ký khách hàng thành viên). Chủ quản: Sơn."""
from __future__ import annotations

from typing import Optional

from fastapi import APIRouter, Depends
from fastapi.responses import JSONResponse
from pydantic import BaseModel, Field

from demo.dependencies import get_customer_service, require_role
from demo.domain.models import DomainError
from demo.services.customer_service import CustomerService

router = APIRouter()


class CustomerCreateIn(BaseModel):
    full_name: str = Field(..., min_length=1)
    phone: str = Field(..., min_length=6)


@router.get("/api/customers")
def api_search_customers(
    phone: Optional[str] = None,
    svc: CustomerService = Depends(get_customer_service),
    user=Depends(require_role("CASHIER", "MANAGER")),
):
    return svc.search(phone)


@router.post("/api/customers", status_code=201)
def api_create_customer(
    body: CustomerCreateIn,
    svc: CustomerService = Depends(get_customer_service),
    user=Depends(require_role("CASHIER", "MANAGER")),
):
    try:
        return svc.create_member(body.full_name, body.phone)
    except DomainError as e:
        return JSONResponse({"error": e.code, **e.extra}, status_code=e.status)
