"""InventorySubsystem (Phú — M4): InventorySubsystemProxy + RecipeCalculator + DI.

Khớp 100% models/04_Architecture_Subsys/subsys_inventory,
models/05_Sequence_State/sd03_inventory_deduct_bom và models/06_Class_Patterns/pattern_di:
- RecipeCalculator quy đổi danh sách món + size + topping thành tổng lượng từng nguyên liệu
- InventorySubsystemProxy (<<subsystem proxy>>) implements IInventoryService qua Constructor Injection
- 0 phụ thuộc vòng: không import Payment, Notification hay AI.
"""
from __future__ import annotations

import math
from decimal import Decimal
from typing import Dict, List, Optional, Tuple

from demo.domain.models import (
    AvailabilityResult,
    DomainError,
    InsufficientStockError,
    InventoryTransaction,
    LowStockAlertDTO,
    OrderItemDTO,
)
from demo.repositories.inventory_repo import IInventoryRepository, InventoryRepoError
from demo.services.interfaces import IInventoryService


class RecipeCalculator:
    """Tính tổng định lượng nguyên liệu (BOM) cho đơn gồm món chính (theo size) và topping (STD)."""

    defaultSize: str = "STD"

    def aggregateWithToppings(self, items: List[OrderItemDTO]) -> List[Tuple[int, str, int]]:
        """Trải phẳng món chính và từng topping gắn kèm thành bộ (product_id, size_code, quantity)."""
        expanded: List[Tuple[int, str, int]] = []
        for item in items:
            qty = int(item.quantity)
            expanded.append((int(item.product_id), (item.size_code or self.defaultSize).upper(), qty))
            for top_id in item.toppings or []:
                expanded.append((int(top_id), self.defaultSize, qty))
        return expanded

    def computeRequiredIngredients(
        self,
        expanded_items: List[Tuple[int, str, int]],
        recipes: List[Dict],
    ) -> Dict[int, Decimal]:
        """Gom tổng lượng cần trừ theo từng ingredient_id (Decimal chính xác)."""
        by_prod_size: Dict[Tuple[int, str], List[Dict]] = {}
        for r in recipes:
            pid = int(r["product_id"])
            sz = str(r["size_code"]).upper()
            by_prod_size.setdefault((pid, sz), []).append(r)

        totals: Dict[int, Decimal] = {}
        for pid, req_size, qty in expanded_items:
            matching = by_prod_size.get((pid, req_size))
            if not matching:
                raise DomainError("MISSING_BOM", 409, product_id=pid, size_code=req_size,
                                  detail="Món hoặc topping chưa có công thức cho kích cỡ đã chọn.")
            for rec in matching:
                ing_id = int(rec["ingredient_id"])
                req = Decimal(str(rec["quantity_required"])) * Decimal(str(qty))
                totals[ing_id] = totals.get(ing_id, Decimal("0")) + req
        return totals


class InventorySubsystemProxy(IInventoryService):
    """<<subsystem proxy>> — cổng duy nhất vào InventorySubsystem (Lesson11 Slide 8)."""

    def __init__(self, repo: IInventoryRepository, calculator: Optional[RecipeCalculator] = None):
        self.repo = repo
        self.calculator = calculator or RecipeCalculator()

    def checkAvailability(self, items: List[OrderItemDTO]) -> AvailabilityResult:
        if not items:
            return AvailabilityResult(is_available=True, missing_items=[])
        expanded = self.calculator.aggregateWithToppings(items)
        prod_ids = [pid for pid, _, _ in expanded]
        recipes = self.repo.find_recipes(prod_ids)
        required = self.calculator.computeRequiredIngredients(expanded, recipes)
        if not required:
            return AvailabilityResult(is_available=True, missing_items=[])

        stock_map = self.repo.get_ingredients_by_ids(list(required.keys()))
        missing = []
        for ing_id, req_qty in required.items():
            ing = stock_map.get(ing_id)
            avail = Decimal(str(ing["stock_qty"])) if ing else Decimal("0")
            if avail < req_qty:
                missing.append(
                    {
                        "ingredient_id": ing_id,
                        "code": ing["code"] if ing else str(ing_id),
                        "name": ing["name"] if ing else f"Ingredient #{ing_id}",
                        "unit": ing["unit"] if ing else "",
                        "required": float(req_qty),
                        "available": float(avail),
                    }
                )
        return AvailabilityResult(is_available=(len(missing) == 0), missing_items=missing)

    def deductByOrder(self, orderId: int, employeeId: int) -> List[InventoryTransaction]:
        """Trừ kho BOM nguyên tử (gọi trong transaction BEGIN IMMEDIATE dùng chung Connection)."""
        raw_items = self.repo.get_order_items_raw(orderId)
        if not raw_items:
            raise DomainError("EMPTY_ORDER", 422)
        for item in raw_items:
            if not item["is_active"] or not item["is_available"]:
                raise DomainError("PRODUCT_UNAVAILABLE", 409, product_id=item["product_id"],
                                  detail="Món hoặc topping hiện không bán được. Hãy sửa đơn trước khi thu tiền.")
        expanded = [(int(r["product_id"]), str(r["size_code"]).upper(), int(r["quantity"])) for r in raw_items]
        recipes = self.repo.find_recipes([pid for pid, _, _ in expanded])
        required = self.calculator.computeRequiredIngredients(expanded, recipes)
        if not required:
            return []

        stock_map = self.repo.get_ingredients_by_ids(list(required.keys()))
        txs: List[InventoryTransaction] = []
        for ing_id, req_qty in sorted(required.items()):
            req_f = float(req_qty)
            rowcount = self.repo.atomic_deduct(ing_id, req_f)
            if rowcount == 0:
                ing = stock_map.get(ing_id, {})
                raise InsufficientStockError(
                    missing_items=[
                        {
                            "ingredient_id": ing_id,
                            "code": ing.get("code", str(ing_id)),
                            "name": ing.get("name", f"Ingredient #{ing_id}"),
                            "unit": ing.get("unit", ""),
                            "required": req_f,
                            "available": float(ing.get("stock_qty", 0)),
                        }
                    ]
                )
            tx_id = self.repo.insert_transaction(
                ingredient_id=ing_id,
                tx_type="DEDUCT",
                qty_change=-req_f,
                employee_id=employeeId,
                order_id=orderId,
                note=f"Trừ kho BOM tự động cho đơn #{orderId}",
            )
            txs.append(
                InventoryTransaction(
                    tx_id=tx_id,
                    ingredient_id=ing_id,
                    tx_type="DEDUCT",
                    qty_change=-req_qty,
                    employee_id=employeeId,
                    order_id=orderId,
                    note=f"Trừ kho BOM tự động cho đơn #{orderId}",
                )
            )
        return txs

    def restockIngredient(
        self,
        ingredientId: int,
        qty: Decimal,
        employeeId: int,
        note: str,
        tx_type: str = "RESTOCK",
    ) -> InventoryTransaction:
        tx_kind = tx_type.upper().strip()
        if tx_kind not in ("RESTOCK", "ADJUST"):
            raise InventoryRepoError("INVALID_TX_TYPE", 422)
        if not isinstance(qty, Decimal) or not qty.is_finite():
            raise InventoryRepoError("INVALID_QTY", 422)
        if tx_kind == "RESTOCK" and qty <= 0:
            raise InventoryRepoError("QTY_MUST_BE_POSITIVE", 422)
        if tx_kind == "ADJUST" and qty == 0:
            raise InventoryRepoError("QTY_CANNOT_BE_ZERO", 422)

        delta = float(qty)
        if not math.isfinite(delta):
            raise InventoryRepoError("INVALID_QTY", 422)
        conn = getattr(self.repo, "conn", None)
        if conn is not None and not conn.in_transaction:
            with conn:
                return self._apply_restock(ingredientId, qty, delta, employeeId, note, tx_kind)
        return self._apply_restock(ingredientId, qty, delta, employeeId, note, tx_kind)

    def _apply_restock(
        self,
        ingredientId: int,
        qty: Decimal,
        delta: float,
        employeeId: int,
        note: str,
        tx_kind: str,
    ) -> InventoryTransaction:
        existing = self.repo.get_ingredients_by_ids([ingredientId])
        if ingredientId not in existing:
            raise InventoryRepoError("INGREDIENT_NOT_FOUND", 404)
        if not math.isfinite(float(existing[ingredientId]["stock_qty"]) + delta):
            raise InventoryRepoError("INVALID_QTY", 422)
        updated = self.repo.add_stock(ingredientId, delta)
        if updated == 0:
            raise InventoryRepoError("STOCK_CANNOT_BE_NEGATIVE", 409)
        tx_id = self.repo.insert_transaction(
            ingredient_id=ingredientId,
            tx_type=tx_kind,
            qty_change=delta,
            employee_id=employeeId,
            order_id=None,
            note=(note or "").strip() or (f"Nhập kho" if tx_kind == "RESTOCK" else "Điều chỉnh kiểm kê"),
        )
        return InventoryTransaction(
            tx_id=tx_id,
            ingredient_id=ingredientId,
            tx_type=tx_kind,
            qty_change=qty,
            employee_id=employeeId,
            order_id=None,
            note=note,
        )

    def refundByVoidOrder(self, orderId: int, employeeId: int) -> List[InventoryTransaction]:
        """Hoàn trả chính xác số lượng nguyên liệu đã trừ khi Manager Void hóa đơn (UC-08)."""
        deducts = self.repo.get_deduct_transactions_for_order(orderId)
        txs: List[InventoryTransaction] = []
        for d in deducts:
            ing_id = int(d["ingredient_id"])
            restore_qty = abs(float(d["qty_change"]))
            if restore_qty <= 0:
                continue
            self.repo.add_stock(ing_id, restore_qty)
            tx_id = self.repo.insert_transaction(
                ingredient_id=ing_id,
                tx_type="REFUND_RESTOCK",
                qty_change=restore_qty,
                employee_id=employeeId,
                order_id=orderId,
                note=f"Hoàn kho do Void hóa đơn #{orderId}",
            )
            txs.append(
                InventoryTransaction(
                    tx_id=tx_id,
                    ingredient_id=ing_id,
                    tx_type="REFUND_RESTOCK",
                    qty_change=Decimal(str(restore_qty)),
                    employee_id=employeeId,
                    order_id=orderId,
                    note=f"Hoàn kho do Void hóa đơn #{orderId}",
                )
            )
        return txs

    def getLowStockAlerts(self) -> List[LowStockAlertDTO]:
        rows = self.repo.find_below_threshold()
        return [
            LowStockAlertDTO(
                ingredient_id=int(r["ingredient_id"]),
                code=r["code"],
                name=r["name"],
                unit=r["unit"],
                stock_qty=float(r["stock_qty"]),
                min_threshold=float(r["min_threshold"]),
            )
            for r in rows
        ]
