"""CatalogService (Tầng Application Service — UC-09 & UC-10: Thực đơn, BOM & Kho).

Tách Presentation khỏi InventoryRepository và giao tiếp với InventorySubsystem /
NotificationSubsystem hoàn toàn qua Abstraction (IInventoryService, INotificationService — DIP).
"""
from __future__ import annotations

from decimal import Decimal
from typing import Any, Dict, List

from demo.domain.models import DomainError
from demo.repositories.inventory_repo import InventoryRepoError, InventoryRepository
from demo.services.interfaces import IInventoryService, INotificationService


class CatalogService:
    def __init__(
        self,
        repo: InventoryRepository,
        inventory_svc: IInventoryService,
        notification_svc: INotificationService,
    ):
        self.repo = repo
        self.inventory_svc = inventory_svc
        self.notification_svc = notification_svc

    # ---------------- UC-09: Menu & BOM ----------------
    def list_categories(self) -> List[Dict[str, Any]]:
        return self.repo.list_categories()

    def create_category(self, name: str, display_order: int = 0) -> Dict[str, Any]:
        try:
            return self.repo.create_category(name, display_order)
        except InventoryRepoError as exc:
            raise DomainError(exc.code, exc.status, **exc.extra)

    def list_products_with_bom(self) -> List[Dict[str, Any]]:
        return self.repo.list_products_with_bom()

    def create_product(
        self,
        category_id: int,
        sku: str,
        name: str,
        base_price: float,
        is_topping: bool = False,
        is_available: bool = True,
    ) -> Dict[str, Any]:
        try:
            return self.repo.create_product(
                category_id=category_id,
                sku=sku,
                name=name,
                base_price=base_price,
                is_topping=is_topping,
                is_available=is_available,
            )
        except InventoryRepoError as exc:
            raise DomainError(exc.code, exc.status, **exc.extra)

    def update_product(self, product_id: int, fields: Dict[str, Any]) -> Dict[str, Any]:
        try:
            return self.repo.update_product(product_id, fields)
        except InventoryRepoError as exc:
            raise DomainError(exc.code, exc.status, **exc.extra)

    def replace_product_bom(self, product_id: int, items: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        try:
            return self.repo.replace_product_bom(product_id, items)
        except InventoryRepoError as exc:
            raise DomainError(exc.code, exc.status, **exc.extra)

    # ---------------- UC-10: Kho nguyên liệu & Cảnh báo tồn thấp ----------------
    def list_ingredients(self) -> List[Dict[str, Any]]:
        return self.repo.list_ingredients()

    def create_ingredient(
        self, code: str, name: str, unit: str, stock_qty: float, min_threshold: float
    ) -> Dict[str, Any]:
        try:
            return self.repo.create_ingredient(code, name, unit, stock_qty, min_threshold)
        except InventoryRepoError as exc:
            raise DomainError(exc.code, exc.status, **exc.extra)

    def restock_or_adjust(
        self, ingredient_id: int, qty: Decimal, employee_id: int, note: str, tx_type: str = "RESTOCK"
    ) -> Dict[str, Any]:
        try:
            tx = self.inventory_svc.restockIngredient(
                ingredientId=ingredient_id,
                qty=qty,
                employeeId=employee_id,
                note=note,
                tx_type=tx_type,
            )
        except InventoryRepoError as exc:
            raise DomainError(exc.code, exc.status, **exc.extra)
        alerts = self.inventory_svc.getLowStockAlerts()
        if alerts:
            self.notification_svc.alertLowStock(alerts)
        return {
            "tx_id": tx.tx_id,
            "ingredient_id": tx.ingredient_id,
            "tx_type": tx.tx_type,
            "qty_change": float(tx.qty_change),
            "note": tx.note,
            "low_stock_count": len(alerts),
        }

    def get_alerts_and_transactions(self, limit: int = 40) -> Dict[str, Any]:
        alerts = self.inventory_svc.getLowStockAlerts()
        return {
            "alerts": [vars(a) for a in alerts],
            "transactions": self.repo.list_transactions(limit=limit),
        }
