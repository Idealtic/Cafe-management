"""SCR-01 — Đăng nhập RBAC & Mở/Đóng ca đối soát quỹ (UC-11). Chủ quản: Sơn."""
from __future__ import annotations

from pathlib import Path
from typing import Optional

from fastapi import APIRouter, Depends, Request
from fastapi.responses import HTMLResponse, JSONResponse
from fastapi.templating import Jinja2Templates
from pydantic import BaseModel, Field

from demo.dependencies import (
    SESSION_COOKIE,
    extract_request_token,
    get_auth_shift_service,
    get_current_user,
    get_optional_user,
    require_role,
)
from demo.domain.models import DomainError
from demo.services.auth_shift_service import AuthShiftService

router = APIRouter()
templates = Jinja2Templates(directory=str(Path(__file__).resolve().parents[1] / "templates"))


class LoginIn(BaseModel):
    username: str = Field(..., min_length=1)
    password: str = Field(..., min_length=1)


class OpenShiftIn(BaseModel):
    opening_cash: float = Field(..., ge=0, strict=True, allow_inf_nan=False)
    note: Optional[str] = None


class CloseShiftIn(BaseModel):
    shift_id: int = Field(..., ge=1)
    actual_cash: float = Field(..., ge=0, strict=True, allow_inf_nan=False)
    note: Optional[str] = None


class ApproveCloseIn(BaseModel):
    shift_id: int = Field(..., ge=1)
    count_id: str = Field(..., min_length=1)


def _err(e: DomainError) -> JSONResponse:
    return JSONResponse({"error": e.code, **e.extra}, status_code=e.status)


@router.get("/shifts", response_class=HTMLResponse)
def shifts_page(request: Request, user=Depends(get_optional_user)):
    return templates.TemplateResponse(request, "scr01_shift.html", {"user": user, "active": "shifts"})


@router.post("/api/auth/login")
def api_login(body: LoginIn, svc: AuthShiftService = Depends(get_auth_shift_service)):
    try:
        res = svc.login(body.username, body.password)
    except DomainError as exc:
        return _err(exc)
    resp = JSONResponse(res)
    resp.set_cookie(key=SESSION_COOKIE, value=res["token"], httponly=True, samesite="lax", path="/")
    return resp


@router.post("/api/auth/logout")
def api_logout(request: Request, svc: AuthShiftService = Depends(get_auth_shift_service)):
    svc.logout(extract_request_token(request))
    resp = JSONResponse({"status": "logged_out"})
    resp.delete_cookie(key=SESSION_COOKIE, path="/")
    return resp


@router.get("/api/auth/me")
def api_me(user=Depends(get_current_user)):
    return user


@router.get("/api/shifts/current")
def api_current_shift(
    user=Depends(require_role("CASHIER", "BARISTA", "MANAGER")),
    svc: AuthShiftService = Depends(get_auth_shift_service),
):
    include_financials = user["role"] in ("CASHIER", "MANAGER")
    return svc.get_shift_dashboard(limit=12, include_financials=include_financials)


@router.post("/api/shifts/open", status_code=201)
def api_open_shift(
    body: OpenShiftIn,
    svc: AuthShiftService = Depends(get_auth_shift_service),
    user=Depends(require_role("CASHIER", "MANAGER")),
):
    try:
        return svc.open_shift(int(user["employee_id"]), body.opening_cash, body.note)
    except DomainError as exc:
        return _err(exc)


@router.post("/api/shifts/close")
def api_close_shift(
    body: CloseShiftIn,
    svc: AuthShiftService = Depends(get_auth_shift_service),
    user=Depends(require_role("CASHIER", "MANAGER")),
):
    try:
        return svc.close_shift(int(user["employee_id"]), body.shift_id, body.actual_cash, body.note)
    except DomainError as exc:
        return _err(exc)


@router.post("/api/shifts/close/approve")
def api_approve_close(
    body: ApproveCloseIn,
    svc: AuthShiftService = Depends(get_auth_shift_service),
    user=Depends(require_role("MANAGER")),
):
    try:
        return svc.close_shift(int(user["employee_id"]), body.shift_id, approval_id=body.count_id)
    except DomainError as exc:
        return _err(exc)
