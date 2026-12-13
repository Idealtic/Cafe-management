"""ReportService (Tầng Application Service — UC-12: Báo cáo thống kê & Quản trị nhẹ)."""
from __future__ import annotations

from typing import Any, Dict, List, Optional

from demo.repositories.report_repo import ReportRepository


class ReportService:
    def __init__(self, repo: ReportRepository):
        self.repo = repo

    def get_overview(self, date_from: str, date_to: str) -> Dict[str, Any]:
        return self.repo.get_overview(date_from, date_to)

    def list_promotions(self) -> List[Dict[str, Any]]:
        return self.repo.list_promotions()

    def toggle_promotion(self, promotion_id: int, is_active: bool) -> Optional[Dict[str, Any]]:
        return self.repo.toggle_promotion(promotion_id, is_active)

    def list_employees(self) -> List[Dict[str, Any]]:
        return self.repo.list_employees()
