"""AI Q&A Router (UC-14 — Read-only + Offline Fallback). Chủ quản: Hoàng."""
from __future__ import annotations

from datetime import date, timedelta
from typing import Optional

from fastapi import APIRouter, Depends
from pydantic import BaseModel, Field

from demo.dependencies import get_ai_service, require_role
from demo.domain.models import DateRange
from demo.services.interfaces import IAIAssistantService

router = APIRouter()


class AIAskIn(BaseModel):
    question: str = Field(..., min_length=1)
    date_from: Optional[str] = None
    date_to: Optional[str] = None


@router.post("/api/ai/ask")
def api_ai_ask(
    body: AIAskIn,
    ai_svc: IAIAssistantService = Depends(get_ai_service),
    user=Depends(require_role("MANAGER")),
):
    today = date.today()
    d_from = body.date_from or (today - timedelta(days=30)).isoformat()
    d_to = body.date_to or today.isoformat()
    res = ai_svc.askAnalyticsQuestion(body.question.strip(), DateRange(date_from=d_from, date_to=d_to))
    return {
        "answer": res.answer,
        "mode": res.mode,
        "data_snapshot": res.data_snapshot,
    }
