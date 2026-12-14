"""FastAPI Entry Point — Cafe POS & Operations Management (Layered 5-Tier + MVC).

Khởi chạy:
    uvicorn demo.main:app --reload
"""
from __future__ import annotations

import importlib
import math
from contextlib import asynccontextmanager
from typing import Any, List

from fastapi import Depends, FastAPI, Request
from fastapi.encoders import jsonable_encoder
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse, RedirectResponse

from demo.db.connection import init_db
from demo.dependencies import get_optional_user

ROUTER_MODULES: List[str] = [
    "demo.presentation.routers.auth_shift_router",
    "demo.presentation.routers.customers_router",
    "demo.presentation.routers.pos_router",
    "demo.presentation.routers.kds_router",
    "demo.presentation.routers.payment_router",
    "demo.presentation.routers.inventory_router",
    "demo.presentation.routers.reports_router",
    "demo.presentation.routers.ai_router",
]


@asynccontextmanager
async def lifespan(_app: FastAPI):
    init_db()
    yield


app = FastAPI(
    title="Cafe POS & Operations Management",
    description="Hệ thống Quản lý Bán hàng & Vận hành Quán Cafe tích hợp Trợ lý AI Hỏi đáp dữ liệu (Read-only)",
    version="1.0.0",
    lifespan=lifespan,
)


def _sanitize_json_value(value: Any) -> Any:
    if isinstance(value, float) and not math.isfinite(value):
        return str(value)
    if isinstance(value, dict):
        return {k: _sanitize_json_value(v) for k, v in value.items()}
    if isinstance(value, (list, tuple)):
        return [_sanitize_json_value(v) for v in value]
    return value


@app.exception_handler(RequestValidationError)
async def _validation_exception_handler(_request: Request, exc: RequestValidationError) -> JSONResponse:
    return JSONResponse(status_code=422, content={"detail": _sanitize_json_value(jsonable_encoder(exc.errors()))})


def _mount_routers(target_app: FastAPI) -> None:
    """Nạp 8 router theo kiến trúc cô lập file (0 conflict giữa 4 nhánh)."""
    for mod_name in ROUTER_MODULES:
        try:
            mod = importlib.import_module(mod_name)
            router = getattr(mod, "router", None)
            if router is not None:
                target_app.include_router(router)
        except ModuleNotFoundError as exc:
            # Bỏ qua duy nhất trường hợp chính module router đó chưa được merge
            if exc.name == mod_name:
                continue
            raise


_mount_routers(app)


@app.get("/", include_in_schema=False)
def root_redirect(user=Depends(get_optional_user)):
    if not user:
        return RedirectResponse(url="/shifts", status_code=302)
    role = user.get("role")
    if role == "BARISTA":
        return RedirectResponse(url="/kds", status_code=302)
    if role == "CASHIER":
        return RedirectResponse(url="/pos", status_code=302)
    return RedirectResponse(url="/reports", status_code=302)


@app.get("/api/health")
def health_check():
    return {"status": "ok", "service": "cafe-pos-mvp"}
