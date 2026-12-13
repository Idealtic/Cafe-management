"""PaymentSubsystem (Hoàng — M3): Adapter Pattern + Simple Factory + Discount Rules.

Khớp 100% models/04_Architecture_Subsys/subsystems_overview_payment_ai và
models/06_Class_Patterns/pattern_adapter_factory (Lesson15a–c & A4):
- IPaymentProcessor <-..▷ CashPaymentProcessor, VietQRPaymentAdapter
- PaymentProcessorFactory.create(method) -> IPaymentProcessor
- IDiscountRule <-..▷ PercentageDiscountRule, FixedAmountDiscountRule, LoyaltyPointDiscountRule
- DiscountRuleFactory.create(promoType) -> IDiscountRule
- PaymentSubsystemProxy (<<subsystem proxy>>) implements IPaymentService
"""
from __future__ import annotations

import hashlib
import hmac
import os
import secrets
from abc import ABC, abstractmethod
from datetime import datetime
from decimal import Decimal
from typing import Optional
from uuid import uuid4

from demo.domain.models import PaymentMethod, PaymentResult, RefundResult
from demo.repositories.payment_repo import PaymentRepository
from demo.services.interfaces import IPaymentService

def _load_vietqr_secret() -> bytes:
    env_secret = os.environ.get("VIETQR_HMAC_SECRET", "").strip()
    if env_secret:
        return env_secret.encode("utf-8")
    return secrets.token_bytes(32)


_VIETQR_SECRET = _load_vietqr_secret()


# =============================================================================
# 1. DISCOUNT RULE FACTORY (Simple Factory + DIP)
# =============================================================================
class IDiscountRule(ABC):
    @abstractmethod
    def apply(self, subtotal: Decimal, value: Decimal) -> Decimal: ...


class PercentageDiscountRule(IDiscountRule):
    def apply(self, subtotal: Decimal, value: Decimal) -> Decimal:
        pct = max(Decimal("0"), min(Decimal("100"), value))
        return (subtotal * pct / Decimal("100")).quantize(Decimal("1"))


class FixedAmountDiscountRule(IDiscountRule):
    def apply(self, subtotal: Decimal, value: Decimal) -> Decimal:
        return min(subtotal, max(Decimal("0"), value)).quantize(Decimal("1"))


class LoyaltyPointDiscountRule(IDiscountRule):
    """Quy tắc đóng băng: 1 điểm = 1.000đ."""

    VND_PER_POINT = Decimal("1000")

    def apply(self, subtotal: Decimal, value: Decimal) -> Decimal:
        raw = max(Decimal("0"), value) * self.VND_PER_POINT
        return min(subtotal, raw).quantize(Decimal("1"))


class DiscountRuleFactory:
    @staticmethod
    def create(promoType: str) -> IDiscountRule:
        key = promoType.upper().strip()
        if key == "PERCENT":
            return PercentageDiscountRule()
        if key == "FIXED":
            return FixedAmountDiscountRule()
        if key == "LOYALTY":
            return LoyaltyPointDiscountRule()
        raise ValueError(f"UNSUPPORTED_DISCOUNT_TYPE: {promoType}")


# =============================================================================
# 2. ADAPTER & FACTORY PATTERN FOR PAYMENT PROCESSORS (NFR-03 & NFR-06)
# =============================================================================
class IPaymentProcessor(ABC):
    @abstractmethod
    def process(self, orderId: int, amount: Decimal, simulate_timeout: bool = False) -> PaymentResult: ...

    @abstractmethod
    def verifyCallback(self, transactionRef: str, signature: str) -> bool: ...

    @abstractmethod
    def refund(self, paymentId: int, reason: str) -> RefundResult: ...


class VietQRGatewayAPI:
    """Adaptee (mô phỏng cổng VietQR ngoài có chữ ký HMAC & cấu hình timeout <= 5s)."""

    def __init__(self, timeout_sec: int = 5):
        self.timeout_sec = timeout_sec

    @staticmethod
    def sign_reference(ref: str) -> str:
        return hmac.new(_VIETQR_SECRET, ref.encode("utf-8"), hashlib.sha256).hexdigest()[:24]

    def createDynamicQR(self, order_id: int, amount_vnd: int, simulate_timeout: bool = False) -> dict:
        if simulate_timeout:
            raise TimeoutError(f"VietQR Gateway timeout > {self.timeout_sec}s")
        ref = f"VQR-{order_id}-{uuid4().hex[:8].upper()}"
        qr_payload = f"VIETQR|BANK=970436|ACC=CAFE-POS-MI3120|AMT={amount_vnd}|REF={ref}"
        return {"gateway_ref": ref, "qr_payload": qr_payload}

    @classmethod
    def simulateWebhookSignature(cls, transaction_ref: str) -> str:
        """Chỉ dùng bởi trình giả lập cổng ngân hàng nội bộ (mock-callback), không trả về browser."""
        return cls.sign_reference(transaction_ref)

    def checkHmacSignature(self, transaction_ref: str, signature: str) -> bool:
        expected = self.sign_reference(transaction_ref)
        return hmac.compare_digest(expected, signature.strip())


class CashPaymentProcessor(IPaymentProcessor):
    """Thanh toán tiền mặt 100% nội bộ LAN (không phụ thuộc Internet — NFR-03)."""

    def process(self, orderId: int, amount: Decimal, simulate_timeout: bool = False) -> PaymentResult:
        ref = f"CASH-{orderId}-{datetime.now().strftime('%H%M%S')}"
        return PaymentResult(
            success=True,
            status="SUCCESS",
            gateway_ref=ref,
            message="Thanh toán tiền mặt thành công.",
        )

    def verifyCallback(self, transactionRef: str, signature: str) -> bool:
        return True

    def refund(self, paymentId: int, reason: str) -> RefundResult:
        return RefundResult(
            success=True,
            payment_id=paymentId,
            status="REFUNDED",
            reason=reason,
            message="Hoàn tiền mặt thành công.",
        )


class VietQRPaymentAdapter(IPaymentProcessor):
    """Object Adapter (Lesson15b): chuyển đổi IPaymentProcessor -> VietQRGatewayAPI."""

    def __init__(self, gateway_api: Optional[VietQRGatewayAPI] = None):
        self._gateway_api = gateway_api or VietQRGatewayAPI(timeout_sec=5)

    def process(self, orderId: int, amount: Decimal, simulate_timeout: bool = False) -> PaymentResult:
        try:
            res = self._gateway_api.createDynamicQR(orderId, int(amount), simulate_timeout=simulate_timeout)
            return PaymentResult(
                success=True,
                status="PENDING",
                gateway_ref=res["gateway_ref"],
                qr_payload=res["qr_payload"],
                message="Đã tạo mã VietQR động — chờ xác nhận callback.",
            )
        except TimeoutError as exc:
            return PaymentResult(
                success=False,
                status="FAILED",
                error_code="GATEWAY_TIMEOUT",
                message=f"{exc}. Hệ thống đề xuất chuyển sang Tiền mặt (Offline Fallback NFR-03).",
            )

    def verifyCallback(self, transactionRef: str, signature: str) -> bool:
        return self._gateway_api.checkHmacSignature(transactionRef, signature)

    def refund(self, paymentId: int, reason: str) -> RefundResult:
        return RefundResult(
            success=True,
            payment_id=paymentId,
            status="REFUNDED",
            reason=reason,
            message="Đã ghi nhận hoàn giao dịch VietQR.",
        )


class PaymentProcessorFactory:
    @staticmethod
    def create(method: PaymentMethod) -> IPaymentProcessor:
        if method == PaymentMethod.CASH:
            return CashPaymentProcessor()
        if method == PaymentMethod.VIETQR:
            return VietQRPaymentAdapter()
        raise ValueError(f"UNSUPPORTED_PAYMENT_METHOD: {method}")


# =============================================================================
# 3. SUBSYSTEM PROXY (Lesson11 Slide 8 — cổng duy nhất vào PaymentSubsystem)
# =============================================================================
class PaymentSubsystemProxy(IPaymentService):
    def __init__(
        self,
        repo: PaymentRepository,
        processor_factory: Optional[PaymentProcessorFactory] = None,
        discount_factory: Optional[DiscountRuleFactory] = None,
    ):
        self.repo = repo
        self.processor_factory = processor_factory or PaymentProcessorFactory()
        self.discount_factory = discount_factory or DiscountRuleFactory()

    def calculateDiscount(self, promo_type: str, subtotal: Decimal, value: Decimal) -> Decimal:
        rule = self.discount_factory.create(promo_type)
        return rule.apply(subtotal, value)

    def createPayment(
        self,
        orderId: int,
        method: PaymentMethod,
        amount: Decimal,
        simulate_timeout: bool = False,
    ) -> PaymentResult:
        processor = self.processor_factory.create(method)
        res = processor.process(orderId, amount, simulate_timeout=simulate_timeout)
        if not res.success:
            return res
        paid_at = datetime.now().strftime("%Y-%m-%d %H:%M:%S") if res.status == "SUCCESS" else None
        payment_id = self.repo.insert_payment(
            order_id=orderId,
            method=method.value,
            amount=float(amount),
            status=res.status,
            gateway_ref=res.gateway_ref,
            paid_at=paid_at,
        )
        res.payment_id = payment_id
        return res

    def verifyCallback(self, transactionRef: str, signature: str) -> bool:
        adapter = self.processor_factory.create(PaymentMethod.VIETQR)
        return adapter.verifyCallback(transactionRef, signature)

    def refundPayment(self, paymentId: int, reason: str) -> RefundResult:
        pay = self.repo.get_payment_by_id(paymentId)
        if not pay:
            return RefundResult(success=False, payment_id=paymentId, status="FAILED", reason=reason, message="PAYMENT_NOT_FOUND")
        method = PaymentMethod(pay["method"])
        processor = self.processor_factory.create(method)
        res = processor.refund(paymentId, reason)
        if res.success:
            self.repo.update_payment_status(paymentId, "REFUNDED")
        return res
