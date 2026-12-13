"""FastAPI Entry Point — Cafe POS & Operations Management (Layered 5-Tier + MVC).

Khởi chạy:
    uvicorn demo.main:app --reload
"""
from __future__ import annotations

import importlib
from contextlib import asynccontextmanager
from typing import List

from fastapi import Depends, FastAPI
from fastapi.responses import RedirectResponse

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
