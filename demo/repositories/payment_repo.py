"""PaymentRepository (Hoàng — M3): truy cập SQLite dùng chung sqlite3.Connection (ACID)."""
from __future__ import annotations

import sqlite3
from datetime import datetime
from typing import Any, Dict, List, Optional


def _now() -> str:
    return datetime.now().strftime("%Y-%m-%d %H:%M:%S")


class PaymentRepository:
    def __init__(self, conn: sqlite3.Connection):
        self.conn = conn

    def _one(self, sql: str, params: tuple = ()) -> Optional[Dict[str, Any]]:
        row = self.conn.execute(sql, params).fetchone()
        return dict(row) if row is not None else None

    def _all(self, sql: str, params: tuple = ()) -> List[Dict[str, Any]]:
        return [dict(r) for r in self.conn.execute(sql, params).fetchall()]

    def get_order_detail(self, order_id: int) -> Optional[Dict[str, Any]]:
        o = self._one(
            """
            SELECT o.*, t.table_code, c.customer_code, c.full_name AS customer_name,
                   c.loyalty_points AS customer_points, s.status AS shift_status
            FROM orders o
            LEFT JOIN cafe_tables t ON t.table_id = o.table_id
            JOIN customers c ON c.customer_id = o.customer_id
            JOIN shifts s ON s.shift_id = o.shift_id
            WHERE o.order_id = ?
            """,
            (order_id,),
        )
        if not o:
            return None
        o["items"] = self._all(
            """
            SELECT oi.order_item_id, oi.parent_order_item_id, oi.product_id, p.name, p.is_active, p.is_available,
                   oi.quantity, oi.size_code, oi.sugar_level, oi.ice_level,
                   oi.unit_price_at_order, oi.note
            FROM order_items oi
            JOIN products p ON p.product_id = oi.product_id
            WHERE oi.order_id = ?
            ORDER BY oi.order_item_id
            """,
            (order_id,),
        )
        return o

    def list_unpaid_orders(self) -> List[Dict[str, Any]]:
        return self._all(
            """
            SELECT o.order_id, o.order_code, o.order_type, o.status, o.payment_status, o.version,
                   o.subtotal_amount, o.discount_amount, o.final_amount, o.created_at,
                   t.table_code, c.customer_code, c.full_name AS customer_name,
                   c.loyalty_points AS customer_points
            FROM orders o
            LEFT JOIN cafe_tables t ON t.table_id = o.table_id
            JOIN customers c ON c.customer_id = o.customer_id
            WHERE o.payment_status = 'UNPAID' AND o.status = 'NEW'
            ORDER BY o.order_id DESC
            """
        )

    def list_paid_orders(self, limit: int = 50) -> List[Dict[str, Any]]:
        return self._all(
            """
            SELECT o.order_id, o.order_code, o.order_type, o.status, o.payment_status,
                   o.subtotal_amount, o.discount_amount, o.points_earned, o.points_redeemed,
                   o.final_amount, o.void_reason, o.created_at, o.updated_at,
                   t.table_code, c.customer_code, c.full_name AS customer_name,
                   s.status AS shift_status,
                   (SELECT p.method FROM payments p WHERE p.order_id = o.order_id ORDER BY p.payment_id DESC LIMIT 1) AS method,
                   (SELECT p.payment_id FROM payments p WHERE p.order_id = o.order_id ORDER BY p.payment_id DESC LIMIT 1) AS payment_id
            FROM orders o
            LEFT JOIN cafe_tables t ON t.table_id = o.table_id
            JOIN customers c ON c.customer_id = o.customer_id
            JOIN shifts s ON s.shift_id = o.shift_id
            WHERE o.payment_status IN ('PAID', 'REFUNDED')
            ORDER BY o.order_id DESC
            LIMIT ?
            """,
            (limit,),
        )

    def get_promotion_by_code(self, voucher_code: str) -> Optional[Dict[str, Any]]:
        return self._one(
            "SELECT * FROM promotions WHERE UPPER(voucher_code) = UPPER(?)",
            (voucher_code.strip(),),
        )

    def get_promotion_by_id(self, promotion_id: int) -> Optional[Dict[str, Any]]:
        return self._one(
            "SELECT * FROM promotions WHERE promotion_id = ?",
            (promotion_id,),
        )

    def list_active_promotions(self) -> List[Dict[str, Any]]:
        return self._all(
            "SELECT promotion_id, voucher_code, name, discount_type, discount_value, min_order_amount "
            "FROM promotions WHERE is_active = 1 ORDER BY promotion_id"
        )

    def insert_payment(
        self,
        order_id: int,
        method: str,
        amount: float,
        status: str,
        gateway_ref: Optional[str] = None,
        paid_at: Optional[str] = None,
    ) -> int:
        cur = self.conn.execute(
            """
            INSERT INTO payments (order_id, method, amount, status, gateway_ref, paid_at, created_at)
            VALUES (?, ?, ?, ?, ?, ?, ?)
            """,
            (order_id, method, amount, status, gateway_ref, paid_at, _now()),
        )
        return int(cur.lastrowid)

    def get_payment_by_id(self, payment_id: int) -> Optional[Dict[str, Any]]:
        return self._one("SELECT * FROM payments WHERE payment_id = ?", (payment_id,))

    def get_payment_by_ref(self, gateway_ref: str) -> Optional[Dict[str, Any]]:
        return self._one("SELECT * FROM payments WHERE gateway_ref = ?", (gateway_ref,))

    def get_success_payment_for_order(self, order_id: int) -> Optional[Dict[str, Any]]:
        return self._one(
            "SELECT * FROM payments WHERE order_id = ? AND status = 'SUCCESS' ORDER BY payment_id DESC LIMIT 1",
            (order_id,),
        )

    def update_payment_status(
        self, payment_id: int, status: str, paid_at: Optional[str] = None
    ) -> None:
        if paid_at is not None:
            self.conn.execute(
                "UPDATE payments SET status = ?, paid_at = ? WHERE payment_id = ?",
                (status, paid_at, payment_id),
            )
        else:
            self.conn.execute(
                "UPDATE payments SET status = ? WHERE payment_id = ?",
                (status, payment_id),
            )

    def fail_pending_payment(self, payment_id: int) -> int:
        return self.conn.execute(
            "UPDATE payments SET status='FAILED' WHERE payment_id=? AND status='PENDING'", (payment_id,)
        ).rowcount

    def clear_failed_qr_preview(self, payment_id: int) -> None:
        self.conn.execute(
            """
            UPDATE orders
            SET promotion_id = NULL, discount_amount = 0, points_redeemed = 0,
                final_amount = ROUND(subtotal_amount * (1 + vat_rate))
            WHERE order_id = (SELECT order_id FROM payments WHERE payment_id = ?)
              AND status = 'NEW' AND payment_status = 'UNPAID'
              AND NOT EXISTS (
                SELECT 1 FROM payments p WHERE p.order_id = orders.order_id AND p.status = 'PENDING'
              )
            """,
            (payment_id,),
        )

    def claim_pending_payment(self, payment_id: int, paid_at: str) -> int:
        cur = self.conn.execute(
            "UPDATE payments SET status = 'SUCCESS', paid_at = ? WHERE payment_id = ? AND status = 'PENDING'",
            (paid_at, payment_id),
        )
        return int(cur.rowcount)

    def invalidate_pending_payments(self, order_id: int) -> int:
        cur = self.conn.execute(
            "UPDATE payments SET status = 'FAILED' WHERE order_id = ? AND status = 'PENDING'",
            (order_id,),
        )
        return int(cur.rowcount)

    def save_draft_discount_preview(
        self,
        order_id: int,
        promotion_id: Optional[int],
        discount_amount: float,
        points_redeemed: int,
        final_amount: float,
    ) -> None:
        self.conn.execute(
            """
            UPDATE orders
            SET promotion_id = ?, discount_amount = ?, points_redeemed = ?, final_amount = ?, updated_at = ?
            WHERE order_id = ?
            """,
            (promotion_id, discount_amount, points_redeemed, final_amount, _now(), order_id),
        )

    def mark_order_paid(
        self,
        order_id: int,
        promotion_id: Optional[int],
        discount_amount: float,
        points_redeemed: int,
        points_earned: int,
        final_amount: float,
    ) -> int:
        cur = self.conn.execute(
            """
            UPDATE orders
            SET payment_status = 'PAID',
                status = 'PENDING',
                promotion_id = ?,
                discount_amount = ?,
                points_redeemed = ?,
                points_earned = ?,
                final_amount = ?,
                updated_at = ?
            WHERE order_id = ? AND payment_status = 'UNPAID' AND status = 'NEW'
            """,
            (promotion_id, discount_amount, points_redeemed, points_earned, final_amount, _now(), order_id),
        )
        return int(cur.rowcount)

    def increment_promotion_usage(self, promotion_id: int) -> int:
        cur = self.conn.execute(
            """
            UPDATE promotions
            SET used_count = used_count + 1
            WHERE promotion_id = ? AND is_active = 1 AND (max_usage IS NULL OR used_count < max_usage)
            """,
            (promotion_id,),
        )
        return int(cur.rowcount)

    def redeem_customer_points(self, customer_id: int, points: int) -> int:
        if points <= 0:
            return 1
        cur = self.conn.execute(
            "UPDATE customers SET loyalty_points = loyalty_points - ? WHERE customer_id = ? AND loyalty_points >= ?",
            (points, customer_id, points),
        )
        return int(cur.rowcount)

    def add_customer_points(self, customer_id: int, points: int) -> int:
        if points <= 0:
            row = self._one("SELECT loyalty_points FROM customers WHERE customer_id = ?", (customer_id,))
            return int(row["loyalty_points"]) if row else 0
        self.conn.execute(
            "UPDATE customers SET loyalty_points = loyalty_points + ? WHERE customer_id = ?",
            (points, customer_id),
        )
        row = self._one("SELECT loyalty_points FROM customers WHERE customer_id = ?", (customer_id,))
        return int(row["loyalty_points"]) if row else 0

    def update_customer_points(self, customer_id: int, delta: int) -> int:
        """Điều chỉnh điểm khi Void hóa đơn (có thể bị kẹp về 0 nếu khách đã tiêu điểm tích được)."""
        self.conn.execute(
            "UPDATE customers SET loyalty_points = MAX(0, loyalty_points + ?) WHERE customer_id = ?",
            (delta, customer_id),
        )
        row = self._one("SELECT loyalty_points FROM customers WHERE customer_id = ?", (customer_id,))
        return int(row["loyalty_points"]) if row else 0

    def mark_order_voided(self, order_id: int, reason: str) -> int:
        cur = self.conn.execute(
            """
            UPDATE orders
            SET payment_status = 'REFUNDED',
                status = 'VOIDED',
                void_reason = ?,
                updated_at = ?
            WHERE order_id = ? AND payment_status = 'PAID' AND status != 'VOIDED'
            """,
            (reason, _now(), order_id),
        )
        return int(cur.rowcount)

    def release_table_if_idle(self, table_id: Optional[int], exclude_order: int) -> None:
        if table_id is None:
            return
        row = self._one(
            """
            SELECT COUNT(*) AS n FROM orders
            WHERE table_id = ? AND order_id <> ?
              AND status IN ('NEW', 'PENDING', 'PREPARING', 'READY')
            """,
            (table_id, exclude_order),
        )
        if row and int(row["n"]) == 0:
            self.conn.execute(
                "UPDATE cafe_tables SET status = 'AVAILABLE' WHERE table_id = ?",
                (table_id,),
            )
