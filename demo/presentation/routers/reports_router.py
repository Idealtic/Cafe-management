"""SCR-06 — Dashboard Báo cáo thống kê (UC-12) & Quản trị nhẹ. Chủ quản: Sơn."""
from __future__ import annotations

from datetime import date, timedelta
from pathlib import Path
from typing import Optional

from fastapi import APIRouter, Depends, Query, Request
from fastapi.responses import HTMLResponse, JSONResponse
from fastapi.templating import Jinja2Templates
from pydantic import BaseModel

from demo.dependencies import get_db, require_role
from demo.repositories.report_repo import ReportRepository

router = APIRouter()
templates = Jinja2Templates(directory=str(Path(__file__).resolve().parents[1] / "templates"))


class PromoToggleIn(BaseModel):
    is_active: bool


@router.get("/reports", response_class=HTMLResponse)
def reports_page(request: Request, user=Depends(require_role("MANAGER"))):
    today = date.today()
    default_from = (today - timedelta(days=30)).isoformat()
    default_to = today.isoformat()
    return templates.TemplateResponse(
        request,
        "scr06_reports.html",
        {"user": user, "active": "reports", "default_from": default_from, "default_to": default_to},
    )


@router.get("/api/reports/overview")
def api_reports_overview(
    date_from: Optional[str] = Query(default=None, alias="from"),
    date_to: Optional[str] = Query(default=None, alias="to"),
    db=Depends(get_db),
    user=Depends(require_role("MANAGER")),
):
    today = date.today()
    d_from = date_from or (today - timedelta(days=30)).isoformat()
    d_to = date_to or today.isoformat()
    return ReportRepository(db).get_overview(d_from, d_to)


@router.get("/api/admin/promotions")
def api_list_promotions(db=Depends(get_db), user=Depends(require_role("MANAGER"))):
    return ReportRepository(db).list_promotions()


@router.patch("/api/admin/promotions/{promotion_id}")
def api_toggle_promotion(
    promotion_id: int,
    body: PromoToggleIn,
    db=Depends(get_db),
    user=Depends(require_role("MANAGER")),
):
    res = ReportRepository(db).toggle_promotion(promotion_id, body.is_active)
    if not res:
        return JSONResponse({"error": "PROMOTION_NOT_FOUND"}, status_code=404)
    return res


@router.get("/api/admin/employees")
def api_list_employees(db=Depends(get_db), user=Depends(require_role("MANAGER"))):
    return ReportRepository(db).list_employees()
