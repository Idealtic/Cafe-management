"""Tầng Domain / Shared Types — Toàn bộ DTOs & Enums đóng băng (KE_HOACH_TONG.md Mục 3.1)."""
from __future__ import annotations

from dataclasses import dataclass, field
from decimal import Decimal
from enum import Enum
from typing import Any, Dict, List, Optional


class Role(str, Enum):
    CASHIER = "CASHIER"
    BARISTA = "BARISTA"
    MANAGER = "MANAGER"


class PaymentMethod(str, Enum):
    CASH = "CASH"
    VIETQR = "VIETQR"


class OrderType(str, Enum):
    DINE_IN = "DINE_IN"
    TAKEAWAY = "TAKEAWAY"


class OrderStatus(str, Enum):
    NEW = "NEW"
    PENDING = "PENDING"
    PREPARING = "PREPARING"
    READY = "READY"
    SERVED = "SERVED"
    CANCELLED = "CANCELLED"
    VOIDED = "VOIDED"


class PaymentStatus(str, Enum):
    UNPAID = "UNPAID"
    PAID = "PAID"
    REFUNDED = "REFUNDED"


class TxType(str, Enum):
    RESTOCK = "RESTOCK"
    DEDUCT = "DEDUCT"
    ADJUST = "ADJUST"
    REFUND_RESTOCK = "REFUND_RESTOCK"


@dataclass
class OrderItemDTO:
    product_id: int
    size_code: str = "S"
    quantity: int = 1
    toppings: List[int] = field(default_factory=list)
    sugar_level: str = "100%"
    ice_level: str = "100%"
    note: Optional[str] = None


@dataclass
class AvailabilityResult:
    is_available: bool
    missing_items: List[Dict[str, Any]] = field(default_factory=list)

    @property
    def missing(self) -> List[Dict[str, Any]]:
        return self.missing_items


@dataclass
class PaymentResult:
    success: bool
    status: str  # SUCCESS | PENDING | FAILED | REFUNDED
    payment_id: Optional[int] = None
    gateway_ref: Optional[str] = None
    qr_payload: Optional[str] = None
    mock_signature: Optional[str] = None
    error_code: Optional[str] = None
    message: str = ""


@dataclass
class RefundResult:
    success: bool
    payment_id: Optional[int] = None
    status: str = "REFUNDED"
    reason: str = ""
    message: str = ""


@dataclass
class InventoryTransaction:
    tx_id: Optional[int]
    ingredient_id: int
    tx_type: str
    qty_change: Decimal
    employee_id: int
    order_id: Optional[int] = None
    note: Optional[str] = None
    created_at: Optional[str] = None


@dataclass
class LowStockAlertDTO:
    ingredient_id: int
    code: str
    name: str
    unit: str
    stock_qty: float
    min_threshold: float


@dataclass
class DateRange:
    date_from: str
    date_to: str


@dataclass
class AnalyticsContextDTO:
    date_from: str
    date_to: str
    revenue_summary: Dict[str, Any] = field(default_factory=dict)
    top_products: List[Dict[str, Any]] = field(default_factory=list)
    low_stock_alerts: List[Dict[str, Any]] = field(default_factory=list)
    shift_summary: List[Dict[str, Any]] = field(default_factory=list)
    ingredient_usage: List[Dict[str, Any]] = field(default_factory=list)


@dataclass
class AIAnswerDTO:
    answer: str
    mode: str  # ONLINE | OFFLINE_FALLBACK
    data_snapshot: Dict[str, Any] = field(default_factory=dict)


class InsufficientStockError(Exception):
    """Ném ra khi trừ kho ACID gặp rowcount == 0 (NFR-05: không cho phép tồn kho âm)."""

    def __init__(self, missing_items: List[Dict[str, Any]], message: str = "INSUFFICIENT_STOCK"):
        super().__init__(message)
        self.missing_items = missing_items


class DomainError(Exception):
    """Lỗi nghiệp vụ chuẩn ở tầng Domain/Application Service."""

    def __init__(self, code: str, http_status: int = 400, **extra: Any):
        super().__init__(code)
        self.code = code
        self.status = http_status
        self.extra = extra


# =============================================================================
# DOMAIN RULES & CONSTANTS (Tầng 3 Domain — tách khỏi Repository/Presentation)
# =============================================================================
SIZE_SURCHARGE: Dict[str, int] = {"S": 0, "STD": 0, "M": 5000, "L": 10000}
VAT_RATE: float = 0.08
OPEN_ORDER_STATUSES = ("NEW", "PENDING", "PREPARING", "READY")
KDS_TRANSITIONS: Dict[str, str] = {
    "PENDING": "PREPARING",
    "PREPARING": "READY",
    "READY": "SERVED",
}


def calculate_unit_price(base_price: float, size_code: str) -> float:
    """Tính đơn giá đồ uống theo kích cỡ (phụ thu S/STD +0đ, M +5.000đ, L +10.000đ)."""
    return float(base_price) + float(SIZE_SURCHARGE[size_code])


def calculate_lines_subtotal(lines: List[Dict[str, Any]]) -> float:
    """Tính tổng tiền hàng trước giảm giá và VAT từ danh sách dòng món đã định giá."""
    return float(
        sum(
            line["quantity"] * (line["unit_price"] + sum(t["unit_price"] for t in line["toppings"]))
            for line in lines
        )
    )


def calculate_order_final_amount(subtotal: float, discount: float = 0.0, vat_rate: float = VAT_RATE) -> int:
    """Tính tổng thanh toán sau giảm giá và thuế VAT (làm tròn đồng)."""
    taxable = max(0.0, float(subtotal) - float(discount))
    return int(round(taxable * (1.0 + float(vat_rate))))


def compute_shift_reconciliation(opening_cash: float, cash_sales: float, actual_cash: float) -> Dict[str, float]:
    """Tính quỹ tiền mặt lý thuyết và chênh lệch khi đóng ca (UC-11)."""
    expected_cash = round(float(opening_cash) + float(cash_sales), 2)
    variance = round(float(actual_cash) - expected_cash, 2)
    return {"expected_cash": expected_cash, "variance": variance}
