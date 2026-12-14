"""OrderCheckoutService (Hoàng — Tầng Application Orchestrator cho UC-06, UC-07, UC-08).

Thực thi đúng giao dịch ACID Pay-first 7 bước (KE_HOACH_TONG.md Mục 2.4 & sd04_payment_acid_tx):
1. BEGIN IMMEDIATE
2. Kiểm tra Order (UNPAID/NEW), Shift (OPEN), voucher & điểm thưởng
3. Gọi IInventoryService.deductByOrder() trên CÙNG sqlite3.Connection (rowcount==0 -> ROLLBACK 409)
4. Gọi IPaymentService.createPayment() & cập nhật Order PAID/PENDING + tích/đổi điểm
5. COMMIT
6. CHỈ SAU KHI COMMIT mới gọi INotificationService.notifyBaristaNewOrder() & alertLowStock().
"""
from __future__ import annotations

import math
import sqlite3
from datetime import datetime
from decimal import Decimal
from typing import Any, Dict, List, Optional, Tuple

from demo.domain.models import (
    DomainError,
    InsufficientStockError,
    OrderItemDTO,
    PaymentMethod,
)
from demo.repositories.payment_repo import PaymentRepository
from demo.services.interfaces import IInventoryService, INotificationService, IPaymentService

POINTS_PER_VND = 10000


class CheckoutError(Exception):
    def __init__(self, code: str, http_status: int = 400, **extra: Any):
        super().__init__(code)
        self.code = code
        self.status = http_status
        self.extra = extra


class OrderCheckoutService:
    def __init__(
        self,
        conn: sqlite3.Connection,
        payment_repo: PaymentRepository,
        payment_svc: IPaymentService,
        inventory_svc: IInventoryService,
        notification_svc: INotificationService,
    ):
        self.conn = conn
        self.repo = payment_repo
        self.payment_svc = payment_svc
        self.inventory_svc = inventory_svc
        self.notification_svc = notification_svc

    def _order_to_item_dtos(self, order: Dict[str, Any]) -> List[OrderItemDTO]:
        items = order.get("items", [])
        mains = [i for i in items if i["parent_order_item_id"] is None]
        tops_by_parent: Dict[int, List[int]] = {}
        for i in items:
            if i["parent_order_item_id"] is not None:
                tops_by_parent.setdefault(i["parent_order_item_id"], []).append(i["product_id"])
        return [
            OrderItemDTO(
                product_id=m["product_id"],
                size_code=m["size_code"],
                quantity=m["quantity"],
                toppings=tops_by_parent.get(m["order_item_id"], []),
                sugar_level=m.get("sugar_level") or "100%",
                ice_level=m.get("ice_level") or "100%",
                note=m.get("note"),
            )
            for m in mains
        ]

    def _compute_pricing(
        self,
        order: Dict[str, Any],
        voucher_code: Optional[str],
        redeem_points: int,
    ) -> Tuple[Optional[int], Decimal, int, Decimal]:
        subtotal = Decimal(str(order["subtotal_amount"]))
        vat_rate = Decimal(str(order["vat_rate"]))
        promo_id: Optional[int] = None
        promo_discount = Decimal("0")

        if voucher_code and voucher_code.strip():
            promo = self.repo.get_promotion_by_code(voucher_code)
            if not promo or not promo["is_active"]:
                raise CheckoutError("INVALID_VOUCHER", 400, detail="Mã khuyến mãi không tồn tại hoặc đã khóa.")
            now_str = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
            if not (promo["valid_from"] <= now_str <= promo["valid_to"]):
                raise CheckoutError("VOUCHER_EXPIRED", 400, detail="Mã khuyến mãi đã hết hiệu lực.")
            if promo["max_usage"] is not None and promo["used_count"] >= promo["max_usage"]:
                raise CheckoutError("VOUCHER_EXHAUSTED", 400, detail="Mã khuyến mãi đã hết lượt dùng.")
            if subtotal < Decimal(str(promo["min_order_amount"])):
                raise CheckoutError(
                    "VOUCHER_MIN_AMOUNT",
                    400,
                    min_order_amount=promo["min_order_amount"],
                    detail=f"Đơn tối thiểu {int(promo['min_order_amount']):,}đ để dùng mã này.",
                )
            promo_id = int(promo["promotion_id"])
            promo_discount = self.payment_svc.calculateDiscount(
                promo["discount_type"], subtotal, Decimal(str(promo["discount_value"]))
            )

        pts = max(0, int(redeem_points or 0))
        point_discount = Decimal("0")
        if pts > 0:
            if order["customer_code"] == "C00":
                raise CheckoutError("WALKIN_NO_POINTS", 400, detail="Khách vãng lai (C00) không thể đổi điểm.")
            if pts > int(order["customer_points"]):
                raise CheckoutError(
                    "INSUFFICIENT_POINTS",
                    400,
                    available_points=order["customer_points"],
                    detail="Số điểm đổi vượt quá điểm hiện có.",
                )
            remaining = max(Decimal("0"), subtotal - promo_discount)
            point_discount = self.payment_svc.calculateDiscount("LOYALTY", remaining, Decimal(str(pts)))

        total_discount = min(subtotal, promo_discount + point_discount)
        taxable = max(Decimal("0"), subtotal - total_discount)
        final_amount = (taxable * (Decimal("1") + vat_rate)).quantize(Decimal("1"))
        if final_amount <= 0:
            raise CheckoutError(
                "FINAL_AMOUNT_MUST_BE_POSITIVE",
                400,
                detail="Số tiền thanh toán sau giảm giá phải lớn hơn 0đ.",
            )
        return promo_id, total_discount, pts, final_amount

    def _begin_immediate(self) -> None:
        if self.conn.in_transaction:
            self.conn.commit()
        try:
            self.conn.execute("BEGIN IMMEDIATE")
        except sqlite3.OperationalError as exc:
            if getattr(exc, "sqlite_errorcode", 0) & 255 in (sqlite3.SQLITE_BUSY, sqlite3.SQLITE_LOCKED):
                raise CheckoutError("DATABASE_BUSY", 503) from exc
            raise

    def _safe_rollback(self) -> None:
        if self.conn.in_transaction:
            self.conn.rollback()

    def _mark_payment_failed(self, payment_id: int) -> None:
        self._begin_immediate()
        try:
            if self.repo.fail_pending_payment(payment_id) == 1:
                self.repo.clear_failed_qr_preview(payment_id)
            self.conn.commit()
        except Exception:
            self._safe_rollback()

    def _get_checkout_order(self, orderId: int, version: int) -> Dict[str, Any]:
        order = self.repo.get_order_detail(orderId)
        if not order:
            raise CheckoutError("ORDER_NOT_FOUND", 404)
        if order["payment_status"] != "UNPAID" or order["status"] != "NEW":
            raise CheckoutError(
                "ORDER_ALREADY_PROCESSED",
                409,
                status=order["status"],
                payment_status=order["payment_status"],
            )
        if order["shift_status"] != "OPEN":
            raise CheckoutError("SHIFT_CLOSED", 409, detail="Ca làm việc đã đóng.")
        if order["version"] != version:
            raise CheckoutError(
                "ORDER_VERSION_CONFLICT", 409,
                detail="Đơn hoặc khách hàng đã thay đổi. Tải lại đơn trước khi thanh toán.",
            )
        if not order["items"]:
            raise CheckoutError("EMPTY_ORDER", 422)
        return order

    def quote_checkout(
        self, order_id: int, version: int, voucher_code: Optional[str], redeem_points: int
    ) -> Dict[str, Any]:
        self.conn.execute("BEGIN")
        try:
            order = self._get_checkout_order(order_id, version)
            _, discount, _, final_amount = self._compute_pricing(order, voucher_code, redeem_points)
            return {"order_id": order_id, "version": version, "final_amount": float(final_amount), "discount_amount": float(discount)}
        finally:
            self._safe_rollback()

    def list_unpaid_orders(self) -> List[Dict[str, Any]]:
        return self.repo.list_unpaid_orders()

    def list_active_promotions(self) -> List[Dict[str, Any]]:
        return self.repo.list_active_promotions()

    def list_paid_orders(self, limit: int = 50) -> List[Dict[str, Any]]:
        return self.repo.list_paid_orders(limit=limit)

    def checkoutOrder(
        self,
        orderId: int,
        method: PaymentMethod,
        employeeId: int,
        version: int,
        cash_received: Optional[float] = None,
        voucher_code: Optional[str] = None,
        redeem_points: int = 0,
        simulate_timeout: bool = False,
    ) -> Dict[str, Any]:
        # Bước 1: Mở khóa ghi nguyên tử ngay từ đầu (chống TOCTOU — Lesson11 Slide 16 & Lesson13 Slide 91-92)
        self._begin_immediate()
        try:
            # Bước 2: Đọc và kiểm tra trạng thái đơn, ca, voucher & điểm bên trong transaction
            order = self._get_checkout_order(orderId, version)
            if method == PaymentMethod.CASH and (
                cash_received is None
                or isinstance(cash_received, bool)
                or not isinstance(cash_received, (int, float))
                or not math.isfinite(cash_received)
                or cash_received < 0
            ):
                raise CheckoutError("CASH_RECEIVED_REQUIRED", 422, detail="Nhập số tiền khách thực đưa.")

            promo_id, total_discount, pts, final_amount = self._compute_pricing(order, voucher_code, redeem_points)

            # ---- NHÁNH VIETQR (2 pha theo sd02_payment_gateway_adapter & Mục 3.2) ----
            if method == PaymentMethod.VIETQR:
                if any(not item["is_active"] or not item["is_available"] for item in order["items"]):
                    raise CheckoutError("PRODUCT_UNAVAILABLE", 409)
                av = self.inventory_svc.checkAvailability(self._order_to_item_dtos(order))
                if not av.is_available:
                    raise CheckoutError("INSUFFICIENT_STOCK", 409, missing=av.missing_items)

                # Vô hiệu hóa các mã QR PENDING cũ của cùng đơn hàng trước khi cấp mã mới
                self.repo.invalidate_pending_payments(orderId)

                pay_res = self.payment_svc.createPayment(
                    orderId, PaymentMethod.VIETQR, final_amount, simulate_timeout=simulate_timeout
                )
                if not pay_res.success:
                    raise CheckoutError(
                        pay_res.error_code or "GATEWAY_TIMEOUT",
                        503,
                        fallback_method="CASH",
                        detail=pay_res.message,
                    )
                self.repo.save_draft_discount_preview(
                    orderId, promo_id, float(total_discount), pts, float(final_amount)
                )
                self.conn.commit()
                return {
                    "order_id": orderId,
                    "order_code": order["order_code"],
                    "payment_id": pay_res.payment_id,
                    "payment_status": "PENDING",
                    "status": "NEW",
                    "final_amount": float(final_amount),
                    "discount_amount": float(total_discount),
                    "gateway_ref": pay_res.gateway_ref,
                    "qr_payload": pay_res.qr_payload,
                    "message": pay_res.message,
                }

            # ---- NHÁNH CASH (ACID Pay-first 7 bước ngay lập tức) ----
            if Decimal(str(cash_received)) < final_amount:
                raise CheckoutError(
                    "INSUFFICIENT_CASH",
                    400,
                    final_amount=float(final_amount),
                    detail="Tiền khách đưa nhỏ hơn số tiền phải thanh toán.",
                )
            change = float(Decimal(str(cash_received)) - final_amount)
            points_earned = int(final_amount // POINTS_PER_VND) if order["customer_code"] != "C00" else 0

            # Bước 3: trừ kho BOM nguyên tử (atomic conditional UPDATE)
            self.inventory_svc.deductByOrder(orderId, employeeId)
            # Bước 4 & 5: ghi nhận thanh toán & cập nhật trạng thái đơn + voucher + điểm (atomic conditional UPDATE)
            self.repo.invalidate_pending_payments(orderId)
            pay_res = self.payment_svc.createPayment(orderId, PaymentMethod.CASH, final_amount)
            if not pay_res.success or pay_res.status != "SUCCESS" or pay_res.payment_id is None:
                raise CheckoutError("PAYMENT_FAILED", 409)
            payment = self.repo.get_payment_by_id(pay_res.payment_id)
            if (
                not payment or payment["order_id"] != orderId or payment["method"] != "CASH"
                or payment["status"] != "SUCCESS" or Decimal(str(payment["amount"])) != final_amount
            ):
                raise CheckoutError("PAYMENT_FAILED", 409)
            if self.repo.mark_order_paid(
                orderId, promo_id, float(total_discount), pts, points_earned, float(final_amount)
            ) != 1:
                raise CheckoutError("ORDER_ALREADY_PROCESSED", 409)
            if promo_id is not None and self.repo.increment_promotion_usage(promo_id) != 1:
                raise CheckoutError("VOUCHER_EXHAUSTED", 409, detail="Mã khuyến mãi đã hết lượt dùng hoặc bị khóa.")
            if order["customer_code"] != "C00":
                if pts > 0 and self.repo.redeem_customer_points(int(order["customer_id"]), pts) != 1:
                    raise CheckoutError("INSUFFICIENT_POINTS", 409, detail="Số điểm đổi vượt quá điểm hiện có.")
                if points_earned > 0:
                    self.repo.add_customer_points(int(order["customer_id"]), points_earned)
            # Bước 6: COMMIT
            self.conn.commit()
        except CheckoutError:
            self._safe_rollback()
            raise
        except DomainError as exc:
            self._safe_rollback()
            raise CheckoutError(exc.code, exc.status, **exc.extra) from exc
        except InsufficientStockError as exc:
            self._safe_rollback()
            raise CheckoutError("INSUFFICIENT_STOCK", 409, missing=exc.missing_items)
        except sqlite3.DatabaseError as exc:
            self._safe_rollback()
            if "ERR_SHIFT_CLOSED" in str(exc):
                raise CheckoutError("SHIFT_CLOSED", 409, detail=str(exc))
            raise
        except Exception:
            self._safe_rollback()
            raise

        # Bước 7: CHỈ SAU KHI COMMIT mới phát sự kiện sang NotificationSubsystem!
        self._notify_after_commit(order)
        return {
            "order_id": orderId,
            "order_code": order["order_code"],
            "payment_id": pay_res.payment_id,
            "payment_status": "PAID",
            "status": "PENDING",
            "subtotal_amount": float(order["subtotal_amount"]),
            "discount_amount": float(total_discount),
            "final_amount": float(final_amount),
            "change": change,
            "points_earned": points_earned,
            "points_redeemed": pts,
        }

    def handleVietQRCallback(self, transaction_ref: str, signature: str, employeeId: int) -> Dict[str, Any]:
        if not self.payment_svc.verifyCallback(transaction_ref, signature):
            raise CheckoutError("INVALID_SIGNATURE", 400, detail="Chữ ký callback VietQR không hợp lệ.")

        now_str = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        pay_id_for_fail: Optional[int] = None

        self._begin_immediate()
        try:
            pay = self.repo.get_payment_by_ref(transaction_ref)
            if not pay:
                raise CheckoutError("PAYMENT_NOT_FOUND", 404)
            pay_id_for_fail = int(pay["payment_id"])

            if pay["status"] == "SUCCESS":
                order = self.repo.get_order_detail(int(pay["order_id"]))
                self._safe_rollback()
                return {
                    "order_id": pay["order_id"],
                    "payment_status": "PAID",
                    "status": order["status"] if order else "PENDING",
                    "final_amount": float(pay["amount"]),
                    "idempotent": True,
                }
            if pay["status"] != "PENDING":
                raise CheckoutError(
                    "PAYMENT_NOT_PENDING",
                    409,
                    status=pay["status"],
                    detail="Mã VietQR này đã hết hiệu lực hoặc đã bị hủy do đơn hàng thay đổi.",
                )

            order = self.repo.get_order_detail(int(pay["order_id"]))
            if not order or order["payment_status"] != "UNPAID" or order["status"] != "NEW":
                raise CheckoutError("ORDER_ALREADY_PROCESSED", 409)
            if order["shift_status"] != "OPEN":
                raise CheckoutError("SHIFT_CLOSED", 409)

            pay_amount = Decimal(str(pay["amount"])).quantize(Decimal("1"))
            order_final = Decimal(str(order["final_amount"])).quantize(Decimal("1"))
            if order_final != pay_amount:
                raise CheckoutError(
                    "ORDER_AMOUNT_CHANGED",
                    409,
                    detail="Giá trị đơn hàng đã thay đổi sau khi tạo VietQR, vui lòng tạo lại mã QR.",
                )

            pts = int(order["points_redeemed"] or 0)
            promo_id = order["promotion_id"]
            discount_amount = float(order["discount_amount"] or 0)
            points_earned = int(pay_amount // POINTS_PER_VND) if order["customer_code"] != "C00" else 0

            # Tái xác thực điều kiện khuyến mãi & điểm bên trong BEGIN IMMEDIATE
            if promo_id is not None:
                promo = self.repo.get_promotion_by_id(int(promo_id))
                if not promo or not promo["is_active"]:
                    raise CheckoutError("INVALID_VOUCHER", 409, detail="Mã khuyến mãi không còn hiệu lực.")
                if not (promo["valid_from"] <= now_str <= promo["valid_to"]):
                    raise CheckoutError("VOUCHER_EXPIRED", 409, detail="Mã khuyến mãi đã hết hạn.")
                if Decimal(str(order["subtotal_amount"])) < Decimal(str(promo["min_order_amount"])):
                    raise CheckoutError("VOUCHER_MIN_AMOUNT", 409, detail="Đơn hàng không còn đạt mức tối thiểu của mã.")
                if self.repo.increment_promotion_usage(int(promo_id)) != 1:
                    raise CheckoutError("VOUCHER_EXHAUSTED", 409, detail="Mã khuyến mãi đã hết lượt dùng.")

            if pts > 0:
                if order["customer_code"] == "C00":
                    raise CheckoutError("WALKIN_NO_POINTS", 409)
                if self.repo.redeem_customer_points(int(order["customer_id"]), pts) != 1:
                    raise CheckoutError("INSUFFICIENT_POINTS", 409, detail="Khách hàng không đủ điểm tại thời điểm xác nhận QR.")

            self.inventory_svc.deductByOrder(int(order["order_id"]), employeeId)
            if self.repo.claim_pending_payment(int(pay["payment_id"]), paid_at=now_str) != 1:
                raise CheckoutError("PAYMENT_NOT_PENDING", 409)
            if self.repo.mark_order_paid(
                int(order["order_id"]), promo_id, discount_amount, pts, points_earned, float(pay_amount)
            ) != 1:
                raise CheckoutError("ORDER_ALREADY_PROCESSED", 409)
            if order["customer_code"] != "C00" and points_earned > 0:
                self.repo.add_customer_points(int(order["customer_id"]), points_earned)
            self.conn.commit()
        except CheckoutError as exc:
            self._safe_rollback()
            if pay_id_for_fail is not None and exc.code in (
                "ORDER_AMOUNT_CHANGED",
                "VOUCHER_EXHAUSTED",
                "VOUCHER_EXPIRED",
                "VOUCHER_MIN_AMOUNT",
                "INVALID_VOUCHER",
                "INSUFFICIENT_POINTS",
            ):
                self._mark_payment_failed(pay_id_for_fail)
            raise
        except DomainError as exc:
            self._safe_rollback()
            if pay_id_for_fail is not None and exc.code in ("MISSING_BOM", "PRODUCT_UNAVAILABLE", "EMPTY_ORDER"):
                self._mark_payment_failed(pay_id_for_fail)
            raise CheckoutError(exc.code, exc.status, **exc.extra) from exc
        except InsufficientStockError as exc:
            self._safe_rollback()
            if pay_id_for_fail is not None:
                self._mark_payment_failed(pay_id_for_fail)
            raise CheckoutError("INSUFFICIENT_STOCK", 409, missing=exc.missing_items)
        except sqlite3.DatabaseError as exc:
            self._safe_rollback()
            if "ERR_SHIFT_CLOSED" in str(exc):
                raise CheckoutError("SHIFT_CLOSED", 409, detail=str(exc))
            raise
        except Exception:
            self._safe_rollback()
            raise

        self._notify_after_commit(order)
        return {
            "order_id": int(order["order_id"]),
            "order_code": order["order_code"],
            "payment_id": int(pay["payment_id"]),
            "payment_status": "PAID",
            "status": "PENDING",
            "final_amount": float(pay_amount),
            "points_earned": points_earned,
            "points_redeemed": pts,
        }

    def voidPaidOrder(self, orderId: int, managerId: int, reason: str) -> Dict[str, Any]:
        clean_reason = (reason or "").strip()
        if not clean_reason:
            raise CheckoutError("VOID_REASON_REQUIRED", 422, detail="Bắt buộc nhập lý do hủy hóa đơn (Void).")

        self._begin_immediate()
        try:
            order = self.repo.get_order_detail(orderId)
            if not order:
                raise CheckoutError("ORDER_NOT_FOUND", 404)
            if order["payment_status"] != "PAID" or order["status"] == "VOIDED":
                raise CheckoutError("ORDER_NOT_VOIDABLE", 409, detail="Chỉ Void được hóa đơn đã thanh toán (PAID).")
            if order["shift_status"] != "OPEN":
                raise CheckoutError("SHIFT_CLOSED", 409, detail="Không thể Void hóa đơn thuộc ca đã CLOSED.")

            if self.repo.mark_order_voided(orderId, clean_reason) != 1:
                raise CheckoutError("ORDER_NOT_VOIDABLE", 409, detail="Đơn hàng đã được Void trước đó.")

            pay = self.repo.get_success_payment_for_order(orderId)
            if not pay:
                raise CheckoutError("PAYMENT_NOT_FOUND", 409)
            refund = self.payment_svc.refundPayment(int(pay["payment_id"]), clean_reason)
            if not refund.success or refund.status != "REFUNDED" or refund.payment_id != pay["payment_id"]:
                raise CheckoutError("REFUND_FAILED", 409)
            updated_payment = self.repo.get_payment_by_id(int(pay["payment_id"]))
            if not updated_payment or updated_payment["status"] != "REFUNDED":
                raise CheckoutError("REFUND_FAILED", 409)
            restored_txs = self.inventory_svc.refundByVoidOrder(orderId, managerId)
            if order["customer_code"] != "C00":
                # Quy tắc đóng băng: MAX(0, loyalty_points + points_redeemed - points_earned)
                delta = int(order["points_redeemed"] or 0) - int(order["points_earned"] or 0)
                self.repo.update_customer_points(int(order["customer_id"]), delta)
            self.repo.release_table_if_idle(order["table_id"], exclude_order=orderId)
            self.conn.commit()
        except CheckoutError:
            self._safe_rollback()
            raise
        except sqlite3.DatabaseError as exc:
            self._safe_rollback()
            if "ERR_SHIFT_CLOSED" in str(exc):
                raise CheckoutError("SHIFT_CLOSED", 409, detail=str(exc))
            raise
        except Exception:
            self._safe_rollback()
            raise

        return {
            "order_id": orderId,
            "order_code": order["order_code"],
            "payment_status": "REFUNDED",
            "status": "VOIDED",
            "void_reason": clean_reason,
            "restored_transactions": len(restored_txs),
        }

    def _notify_after_commit(self, order: Dict[str, Any]) -> None:
        try:
            dtos = self._order_to_item_dtos(order)
            self.notification_svc.notifyBaristaNewOrder(
                int(order["order_id"]), order.get("table_code") or "Mang về", dtos
            )
            alerts = self.inventory_svc.getLowStockAlerts()
            self.notification_svc.alertLowStock(alerts)
        except Exception:
            # Lỗi thông báo không được làm hỏng kết quả thanh toán đã COMMIT
            pass
