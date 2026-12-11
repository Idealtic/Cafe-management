"""Customers Router (UC-13 — Tra cứu & Đăng ký khách hàng thành viên). Chủ quản: Sơn."""
from __future__ import annotations

from typing import Optional

from fastapi import APIRouter, Depends
from fastapi.responses import JSONResponse
from pydantic import BaseModel, Field

from demo.dependencies import get_db, require_role
from demo.repositories.customer_repo import CustomerRepoError, CustomerRepository

router = APIRouter()


class CustomerCreateIn(BaseModel):
    full_name: str = Field(..., min_length=1)
    phone: str = Field(..., min_length=6)


@router.get("/api/customers")
def api_search_customers(
    phone: Optional[str] = None,
    db=Depends(get_db),
    user=Depends(require_role("CASHIER", "MANAGER")),
):
    return CustomerRepository(db).search(phone)


@router.post("/api/customers", status_code=201)
def api_create_customer(
    body: CustomerCreateIn,
    db=Depends(get_db),
    user=Depends(require_role("CASHIER", "MANAGER")),
):
    try:
        return CustomerRepository(db).create_member(body.full_name, body.phone)
    except CustomerRepoError as e:
        return JSONResponse({"error": e.code, **e.extra}, status_code=e.status)
