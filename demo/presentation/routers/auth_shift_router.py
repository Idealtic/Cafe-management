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
    create_session_token,
    get_current_user,
    get_db,
    get_optional_user,
    require_role,
    verify_password,
)
from demo.repositories.shift_repo import ShiftRepoError, ShiftRepository

router = APIRouter()
templates = Jinja2Templates(directory=str(Path(__file__).resolve().parents[1] / "templates"))


class LoginIn(BaseModel):
    username: str = Field(..., min_length=1)
    password: str = Field(..., min_length=1)


class OpenShiftIn(BaseModel):
    opening_cash: float = Field(..., ge=0)
    note: Optional[str] = None


class CloseShiftIn(BaseModel):
    actual_cash: float = Field(..., ge=0)
    note: Optional[str] = None


def _err(e: ShiftRepoError) -> JSONResponse:
    return JSONResponse({"error": e.code, **e.extra}, status_code=e.status)


@router.get("/shifts", response_class=HTMLResponse)
def shifts_page(request: Request, user=Depends(get_optional_user)):
    return templates.TemplateResponse(request, "scr01_shift.html", {"user": user, "active": "shifts"})


@router.post("/api/auth/login")
def api_login(body: LoginIn, db=Depends(get_db)):
    repo = ShiftRepository(db)
    emp = repo.find_employee_by_username(body.username)
    if not emp or not emp["is_active"] or not verify_password(body.password, emp["password_hash"]):
        return JSONResponse({"error": "INVALID_CREDENTIALS", "detail": "Sai tài khoản hoặc mật khẩu."}, status_code=401)
    user_payload = {
        "employee_id": int(emp["employee_id"]),
        "username": emp["username"],
        "full_name": emp["full_name"],
        "role": emp["role"],
    }
    token = create_session_token(user_payload)
    resp = JSONResponse({"user": user_payload, "token": token})
    resp.set_cookie(key=SESSION_COOKIE, value=token, httponly=True, samesite="lax", path="/")
    return resp


@router.post("/api/auth/logout")
def api_logout():
    resp = JSONResponse({"status": "logged_out"})
    resp.delete_cookie(key=SESSION_COOKIE, path="/")
    return resp


@router.get("/api/auth/me")
def api_me(user=Depends(get_current_user)):
    return user


@router.get("/api/shifts/current")
def api_current_shift(db=Depends(get_db), user=Depends(require_role("CASHIER", "BARISTA", "MANAGER"))):
    repo = ShiftRepository(db)
    return {
        "current_shift": repo.get_current_open_shift(),
        "recent_shifts": repo.list_recent_shifts(limit=12),
    }


@router.post("/api/shifts/open", status_code=201)
def api_open_shift(body: OpenShiftIn, db=Depends(get_db), user=Depends(require_role("CASHIER", "MANAGER"))):
    try:
        return ShiftRepository(db).open_shift(int(user["employee_id"]), body.opening_cash, body.note)
    except ShiftRepoError as e:
        return _err(e)


@router.post("/api/shifts/close")
def api_close_shift(body: CloseShiftIn, db=Depends(get_db), user=Depends(require_role("CASHIER", "MANAGER"))):
    try:
        return ShiftRepository(db).close_shift(int(user["employee_id"]), body.actual_cash, body.note)
    except ShiftRepoError as e:
        return _err(e)
