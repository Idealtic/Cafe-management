"""CustomerService (Tầng Application Service — UC-13: Khách hàng thành viên)."""
from __future__ import annotations

from typing import Any, Dict, List, Optional

from demo.domain.models import DomainError
from demo.repositories.customer_repo import CustomerRepoError, CustomerRepository


class CustomerService:
    def __init__(self, repo: CustomerRepository):
        self.repo = repo

    def search(self, phone: Optional[str] = None) -> List[Dict[str, Any]]:
        return self.repo.search(phone)

    def create_member(self, full_name: str, phone: str) -> Dict[str, Any]:
        try:
            return self.repo.create_member(full_name, phone)
        except CustomerRepoError as exc:
            raise DomainError(exc.code, exc.status, **exc.extra)
