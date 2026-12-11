"""4 Interface chuẩn của 4 Subsystems đóng băng (KE_HOACH_TONG.md Mục 2.5 & Lesson10/11)."""
from __future__ import annotations

from abc import ABC, abstractmethod
from decimal import Decimal
from typing import List

from demo.domain.models import (
    AIAnswerDTO,
    AnalyticsContextDTO,
    AvailabilityResult,
    DateRange,
    InventoryTransaction,
    LowStockAlertDTO,
    OrderItemDTO,
    PaymentMethod,
    PaymentResult,
    RefundResult,
)


class IPaymentService(ABC):
    """Giao diện PaymentSubsystem (Hoàng)."""

    @abstractmethod
    def createPayment(self, orderId: int, method: PaymentMethod, amount: Decimal) -> PaymentResult: ...

    @abstractmethod
    def verifyCallback(self, transactionRef: str, signature: str) -> bool: ...

    @abstractmethod
    def refundPayment(self, paymentId: int, reason: str) -> RefundResult: ...


class IInventoryService(ABC):
    """Giao diện InventorySubsystem (Phú)."""

    @abstractmethod
    def checkAvailability(self, items: List[OrderItemDTO]) -> AvailabilityResult: ...

    @abstractmethod
    def deductByOrder(self, orderId: int, employeeId: int) -> List[InventoryTransaction]: ...

    @abstractmethod
    def restockIngredient(
        self, ingredientId: int, qty: Decimal, employeeId: int, note: str
    ) -> InventoryTransaction: ...

    @abstractmethod
    def refundByVoidOrder(self, orderId: int, employeeId: int) -> List[InventoryTransaction]: ...

    @abstractmethod
    def getLowStockAlerts(self) -> List[LowStockAlertDTO]: ...


class INotificationService(ABC):
    """Giao diện NotificationSubsystem (Chi)."""

    @abstractmethod
    def notifyBaristaNewOrder(self, orderId: int, tableCode: str, items: List[OrderItemDTO]) -> None: ...

    @abstractmethod
    def notifyOrderReady(self, orderId: int, tableCode: str) -> None: ...

    @abstractmethod
    def alertLowStock(self, alerts: List[LowStockAlertDTO]) -> None: ...


class IAIAssistantService(ABC):
    """Giao diện AIAssistantSubsystem — Read-only (Hoàng)."""

    @abstractmethod
    def askAnalyticsQuestion(self, question: str, dateRange: DateRange) -> AIAnswerDTO: ...

    @abstractmethod
    def buildReadOnlyContext(self, dateRange: DateRange) -> AnalyticsContextDTO: ...
