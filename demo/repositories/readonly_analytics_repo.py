"""ReadOnlyAnalyticsRepository (Hoàng — M7): CHỈ ĐỌC (SELECT-only, NFR-02).

Kết nối được mở bằng mode=ro + PRAGMA query_only = ON, đảm bảo tuyệt đối
AIAssistantSubsystem không thể ghi/sửa/xóa CSDL và không dùng bảng AIChatLog.
"""
from __future__ import annotations

import sqlite3
from typing import Any, Dict, List


class ReadOnlyAnalyticsRepository:
    def __init__(self, ro_conn: sqlite3.Connection):
        self.conn = ro_conn

    def _all(self, sql: str, params: tuple = ()) -> List[Dict[str, Any]]:
        return [dict(r) for r in self.conn.execute(sql, params).fetchall()]

    def _one(self, sql: str, params: tuple = ()) -> Dict[str, Any]:
        row = self.conn.execute(sql, params).fetchone()
        return dict(row) if row is not None else {}

    def get_revenue_summary(self, date_from: str, date_to: str) -> Dict[str, Any]:
        d_from = f"{date_from} 00:00:00"
        d_to = f"{date_to} 23:59:59"
        row = self._one(
            """
            SELECT
                COUNT(CASE WHEN payment_status = 'PAID' AND status != 'VOIDED' THEN 1 END) AS paid_orders,
                COALESCE(SUM(CASE WHEN payment_status = 'PAID' AND status != 'VOIDED' THEN final_amount ELSE 0 END), 0) AS total_revenue,
                COALESCE(SUM(CASE WHEN payment_status = 'PAID' AND status != 'VOIDED' THEN discount_amount ELSE 0 END), 0) AS total_discount,
                COUNT(CASE WHEN status = 'VOIDED' THEN 1 END) AS voided_orders,
                COUNT(CASE WHEN status = 'CANCELLED' THEN 1 END) AS cancelled_orders,
                COUNT(CASE WHEN payment_status = 'UNPAID' AND status = 'NEW' THEN 1 END) AS open_draft_orders
            FROM orders
            WHERE created_at BETWEEN ? AND ?
            """,
            (d_from, d_to),
        )
        paid = int(row.get("paid_orders") or 0)
        rev = float(row.get("total_revenue") or 0)
        row["avg_order_value"] = round(rev / paid, 0) if paid > 0 else 0
        return row

    def get_top_products(self, date_from: str, date_to: str, limit: int = 5) -> List[Dict[str, Any]]:
        d_from = f"{date_from} 00:00:00"
        d_to = f"{date_to} 23:59:59"
        return self._all(
            """
            SELECT p.product_id, p.name, p.is_topping,
                   SUM(oi.quantity) AS total_qty,
                   SUM(oi.quantity * oi.unit_price_at_order) AS gross_sales
            FROM order_items oi
            JOIN orders o ON o.order_id = oi.order_id
            JOIN products p ON p.product_id = oi.product_id
            WHERE o.payment_status = 'PAID' AND o.status != 'VOIDED'
              AND o.created_at BETWEEN ? AND ?
            GROUP BY p.product_id, p.name, p.is_topping
            ORDER BY total_qty DESC, gross_sales DESC
            LIMIT ?
            """,
            (d_from, d_to, limit),
        )

    def get_low_stock_ingredients(self) -> List[Dict[str, Any]]:
        return self._all(
            """
            SELECT ingredient_id, code, name, unit, stock_qty, min_threshold
            FROM ingredients
            WHERE stock_qty <= min_threshold
            ORDER BY (stock_qty - min_threshold) ASC
            """
        )

    def get_all_ingredients_stock(self) -> List[Dict[str, Any]]:
        return self._all(
            "SELECT ingredient_id, code, name, unit, stock_qty, min_threshold FROM ingredients ORDER BY name"
        )

    def get_ingredient_usage(self, date_from: str, date_to: str, limit: int = 8) -> List[Dict[str, Any]]:
        d_from = f"{date_from} 00:00:00"
        d_to = f"{date_to} 23:59:59"
        return self._all(
            """
            SELECT i.code, i.name, i.unit,
                   ROUND(SUM(ABS(it.qty_change)), 2) AS total_deducted
            FROM inventory_transactions it
            JOIN ingredients i ON i.ingredient_id = it.ingredient_id
            WHERE it.tx_type = 'DEDUCT' AND it.created_at BETWEEN ? AND ?
            GROUP BY i.ingredient_id, i.code, i.name, i.unit
            ORDER BY total_deducted DESC
            LIMIT ?
            """,
            (d_from, d_to, limit),
        )

    def get_shift_summary(self, date_from: str, date_to: str) -> List[Dict[str, Any]]:
        d_from = f"{date_from} 00:00:00"
        d_to = f"{date_to} 23:59:59"
        return self._all(
            """
            SELECT s.shift_id, s.status, s.opened_at, s.closed_at,
                   s.opening_cash, s.expected_cash, s.actual_cash, s.variance,
                   e.full_name AS opened_by_name
            FROM shifts s
            JOIN employees e ON e.employee_id = s.opened_by
            WHERE s.opened_at BETWEEN ? AND ?
            ORDER BY s.shift_id DESC
            LIMIT 10
            """,
            (d_from, d_to),
        )
