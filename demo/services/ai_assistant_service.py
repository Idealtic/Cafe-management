"""AIAssistantSubsystem (Hoàng — M7 Read-only): Adapter + Factory + Offline Fallback (NFR-02/03/06).

Khớp 100% models/04_Architecture_Subsys/subsystems_overview_payment_ai và
models/06_Class_Patterns/pattern_adapter_factory:
- ILLMProvider <-..▷ GeminiLLMAdapter, OfflineRuleEngineAdapter
- LLMProviderFactory.create(hasApiKey) -> ILLMProvider
- AIAssistantProxy (<<subsystem proxy>>) implements IAIAssistantService
- Chỉ dùng ReadOnlyAnalyticsRepository (SELECT-only, không bảng AIChatLog).
"""
from __future__ import annotations

import json
import os
import unicodedata
from abc import ABC, abstractmethod
from typing import Any, Dict, Optional

import httpx

from demo.domain.models import AIAnswerDTO, AnalyticsContextDTO, DateRange
from demo.repositories.readonly_analytics_repo import ReadOnlyAnalyticsRepository
from demo.services.interfaces import IAIAssistantService


def _norm_vn(text: str) -> str:
    s = unicodedata.normalize("NFD", (text or "").lower())
    s = "".join(ch for ch in s if unicodedata.category(ch) != "Mn")
    return s.replace("đ", "d")


class ILLMProvider(ABC):
    @abstractmethod
    def generateAnswer(self, question: str, ctx: AnalyticsContextDTO) -> AIAnswerDTO: ...


class OfflineRuleEngineAdapter(ILLMProvider):
    """Adapter Offline Fallback (NFR-03): trả lời tiếng Việt theo số liệu SQLite thật 100% không cần Internet."""

    def generateAnswer(self, question: str, ctx: AnalyticsContextDTO) -> AIAnswerDTO:
        q = _norm_vn(question)
        rev = ctx.revenue_summary
        top = ctx.top_products
        low = ctx.low_stock_alerts
        usage = ctx.ingredient_usage
        shifts = ctx.shift_summary

        parts = []
        matched = False

        if any(k in q for k in ("doanh thu", "tong thu", "ban duoc", "bao nhieu don", "hoa don", "trung binh", "void", "huy")):
            matched = True
            parts.append(
                f"📊 **Doanh thu ({ctx.date_from} → {ctx.date_to}):** "
                f"{int(rev.get('total_revenue', 0)):,}đ từ {rev.get('paid_orders', 0)} hóa đơn đã thanh toán "
                f"(trung bình {int(rev.get('avg_order_value', 0)):,}đ/đơn; tổng giảm giá {int(rev.get('total_discount', 0)):,}đ; "
                f"hủy Void: {rev.get('voided_orders', 0)}, hủy nháp: {rev.get('cancelled_orders', 0)})."
            )

        if any(k in q for k in ("top", "ban chay", "mon nao", "nhieu nhat", "san pham", "thuc don", "do uong")):
            matched = True
            if top:
                lines = [
                    f"  {i + 1}. {p['name']}: {int(p['total_qty'])} phần ({int(p['gross_sales']):,}đ)"
                    for i, p in enumerate(top)
                ]
                parts.append("☕ **Top món bán chạy:**\n" + "\n".join(lines))
            else:
                parts.append("☕ Chưa có dữ liệu món đã thanh toán trong khoảng ngày này.")

        if any(k in q for k in ("kho", "ton", "het", "nguyen lieu", "canh bao", "tieu hao", "nhap")):
            matched = True
            if low:
                lines = [
                    f"  • {i['name']} ({i['code']}): còn {i['stock_qty']} {i['unit']} / ngưỡng tối thiểu {i['min_threshold']} {i['unit']}"
                    for i in low
                ]
                parts.append("⚠️ **Nguyên liệu dưới ngưỡng cảnh báo tồn thấp:**\n" + "\n".join(lines))
            else:
                parts.append("✅ Hiện không có nguyên liệu nào dưới ngưỡng cảnh báo tồn thấp.")
            if usage:
                u_lines = [f"  • {u['name']}: đã tiêu hao {u['total_deducted']} {u['unit']}" for u in usage[:5]]
                parts.append("📦 **Tiêu hao nguyên liệu theo BOM:**\n" + "\n".join(u_lines))

        if any(k in q for k in ("ca", "quy", "lech", "shift", "doi soat")):
            matched = True
            if shifts:
                s_lines = [
                    f"  • Ca #{s['shift_id']} ({s['status']}, {s['opened_by_name']}): quỹ đầu {int(s['opening_cash']):,}đ"
                    + (f", lệch {int(s['variance']):+,}đ" if s["variance"] is not None else ", đang mở")
                    for s in shifts[:5]
                ]
                parts.append("🕒 **Tình hình ca làm việc gần nhất:**\n" + "\n".join(s_lines))
            else:
                parts.append("🕒 Không có ca làm việc nào trong khoảng ngày đã chọn.")

        if not matched:
            top_text = (
                ", ".join(f"{p['name']} ({int(p['total_qty'])})" for p in top[:3])
                if top
                else "chưa có đơn PAID"
            )
            low_text = (
                ", ".join(f"{i['name']} ({i['stock_qty']}/{i['min_threshold']} {i['unit']})" for i in low)
                if low
                else "an toàn (0 cảnh báo)"
            )
            parts.append(
                f"📌 **Tổng quan vận hành ({ctx.date_from} → {ctx.date_to}):**\n"
                f"• Doanh thu: {int(rev.get('total_revenue', 0)):,}đ ({rev.get('paid_orders', 0)} đơn đã thanh toán, "
                f"{rev.get('open_draft_orders', 0)} đơn nháp đang mở).\n"
                f"• Món bán chạy: {top_text}.\n"
                f"• Cảnh báo tồn kho thấp: {low_text}."
            )

        return AIAnswerDTO(
            answer="\n\n".join(parts),
            mode="OFFLINE_FALLBACK",
            data_snapshot={
                "date_from": ctx.date_from,
                "date_to": ctx.date_to,
                "revenue_summary": rev,
                "top_products": top,
                "low_stock_count": len(low),
                "low_stock_alerts": low,
            },
        )


class GeminiLLMAdapter(ILLMProvider):
    """Adapter gọi Google Gemini API với timeout <= 5s; tự động fallback OfflineRuleEngineAdapter nếu lỗi mạng."""

    def __init__(self, api_key: str, timeout_sec: float = 5.0, fallback: Optional[OfflineRuleEngineAdapter] = None):
        self._api_key = api_key
        self._timeout = timeout_sec
        self._fallback = fallback or OfflineRuleEngineAdapter()

    def generateAnswer(self, question: str, ctx: AnalyticsContextDTO) -> AIAnswerDTO:
        snapshot = {
            "date_from": ctx.date_from,
            "date_to": ctx.date_to,
            "revenue_summary": ctx.revenue_summary,
            "top_products": ctx.top_products,
            "low_stock_alerts": ctx.low_stock_alerts,
            "ingredient_usage": ctx.ingredient_usage,
        }
        prompt = (
            "Bạn là trợ lý phân tích dữ liệu chỉ đọc (Read-only) của quán Cafe POS. "
            "Chỉ trả lời ngắn gọn bằng tiếng Việt dựa trên dữ liệu JSON sau, không bịa số liệu.\n"
            f"Dữ liệu: {json.dumps(snapshot, ensure_ascii=False)}\n"
            f"Câu hỏi: {question}"
        )
        url = (
            "https://generativelanguage.googleapis.com/v1beta/models/"
            f"gemini-2.0-flash:generateContent?key={self._api_key}"
        )
        try:
            with httpx.Client(timeout=self._timeout) as client:
                resp = client.post(url, json={"contents": [{"parts": [{"text": prompt}]}]})
                resp.raise_for_status()
                data = resp.json()
                text = data["candidates"][0]["content"]["parts"][0]["text"]
                return AIAnswerDTO(answer=text.strip(), mode="ONLINE", data_snapshot=snapshot)
        except Exception:
            return self._fallback.generateAnswer(question, ctx)


class LLMProviderFactory:
    @staticmethod
    def create(api_key: Optional[str] = None) -> ILLMProvider:
        key = (api_key if api_key is not None else os.environ.get("GEMINI_API_KEY", "")).strip()
        if key:
            return GeminiLLMAdapter(api_key=key, timeout_sec=5.0)
        return OfflineRuleEngineAdapter()


class AIAssistantProxy(IAIAssistantService):
    """<<subsystem proxy>> — cổng duy nhất vào AIAssistantSubsystem (Read-only)."""

    def __init__(
        self,
        analytics_repo: ReadOnlyAnalyticsRepository,
        llm_factory: Optional[LLMProviderFactory] = None,
    ):
        self.repo = analytics_repo
        self.llm_factory = llm_factory or LLMProviderFactory()

    def buildReadOnlyContext(self, dateRange: DateRange) -> AnalyticsContextDTO:
        return AnalyticsContextDTO(
            date_from=dateRange.date_from,
            date_to=dateRange.date_to,
            revenue_summary=self.repo.get_revenue_summary(dateRange.date_from, dateRange.date_to),
            top_products=self.repo.get_top_products(dateRange.date_from, dateRange.date_to),
            low_stock_alerts=self.repo.get_low_stock_ingredients(),
            shift_summary=self.repo.get_shift_summary(dateRange.date_from, dateRange.date_to),
            ingredient_usage=self.repo.get_ingredient_usage(dateRange.date_from, dateRange.date_to),
        )

    def askAnalyticsQuestion(self, question: str, dateRange: DateRange) -> AIAnswerDTO:
        ctx = self.buildReadOnlyContext(dateRange)
        provider = self.llm_factory.create()
        return provider.generateAnswer(question, ctx)
