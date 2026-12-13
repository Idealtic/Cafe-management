"""ReportRepository (Sơn — M5): Báo cáo thống kê vận hành (UC-12) & Quản trị nhẹ."""
from __future__ import annotations

import sqlite3
from typing import Any, Dict, List


class ReportRepository:
    def __init__(self, conn: sqlite3.Connection):
        self.conn = conn

    def _one(self, sql: str, params: tuple = ()) -> Dict[str, Any]:
        row = self.conn.execute(sql, params).fetchone()
        return dict(row) if row is not None else {}

    def _all(self, sql: str, params: tuple = ()) -> List[Dict[str, Any]]:
        return [dict(r) for r in self.conn.execute(sql, params).fetchall()]

    def get_overview(self, date_from: str, date_to: str) -> Dict[str, Any]:
        d_from = f"{date_from} 00:00:00"
        d_to = f"{date_to} 23:59:59"

        summary = self._one(
            """
            SELECT
                COUNT(CASE WHEN payment_status = 'PAID' AND status != 'VOIDED' THEN 1 END) AS paid_orders,
                COALESCE(SUM(CASE WHEN payment_status = 'PAID' AND status != 'VOIDED' THEN final_amount ELSE 0 END), 0) AS total_revenue,
                COALESCE(SUM(CASE WHEN payment_status = 'PAID' AND status != 'VOIDED' THEN discount_amount ELSE 0 END), 0) AS total_discount,
                COUNT(CASE WHEN status = 'VOIDED' THEN 1 END) AS voided_orders,
                COUNT(CASE WHEN status = 'CANCELLED' THEN 1 END) AS cancelled_orders
            FROM orders
            WHERE created_at BETWEEN ? AND ?
            """,
            (d_from, d_to),
        )
        paid = int(summary.get("paid_orders") or 0)
        rev = float(summary.get("total_revenue") or 0)
        summary["avg_order_value"] = round(rev / paid, 0) if paid > 0 else 0

        by_day = self._all(
            """
            SELECT substr(created_at, 1, 10) AS day,
                   COUNT(*) AS orders_count,
                   ROUND(SUM(final_amount), 0) AS revenue
            FROM orders
            WHERE payment_status = 'PAID' AND status != 'VOIDED'
              AND created_at BETWEEN ? AND ?
            GROUP BY substr(created_at, 1, 10)
            ORDER BY day DESC
            """,
            (d_from, d_to),
        )

        top_products = self._all(
            """
            SELECT p.sku, p.name, p.is_topping,
                   SUM(oi.quantity) AS total_qty,
                   ROUND(SUM(oi.quantity * oi.unit_price_at_order), 0) AS gross_sales
            FROM order_items oi
            JOIN orders o ON o.order_id = oi.order_id
            JOIN products p ON p.product_id = oi.product_id
            WHERE o.payment_status = 'PAID' AND o.status != 'VOIDED'
              AND o.created_at BETWEEN ? AND ?
            GROUP BY p.product_id, p.sku, p.name, p.is_topping
            ORDER BY total_qty DESC, gross_sales DESC
            LIMIT 10
            """,
            (d_from, d_to),
        )

        ingredient_usage = self._all(
            """
            SELECT i.code, i.name, i.unit, i.stock_qty, i.min_threshold,
                   ROUND(COALESCE(SUM(CASE WHEN it.tx_type = 'DEDUCT' THEN ABS(it.qty_change) ELSE 0 END), 0), 2) AS total_deducted,
                   ROUND(COALESCE(SUM(CASE WHEN it.tx_type = 'RESTOCK' THEN it.qty_change ELSE 0 END), 0), 2) AS total_restocked
            FROM ingredients i
            LEFT JOIN inventory_transactions it
              ON it.ingredient_id = i.ingredient_id AND it.created_at BETWEEN ? AND ?
            GROUP BY i.ingredient_id, i.code, i.name, i.unit, i.stock_qty, i.min_threshold
            ORDER BY total_deducted DESC, i.ingredient_id
            """,
            (d_from, d_to),
        )

        return {
            "date_from": date_from,
            "date_to": date_to,
            "summary": summary,
            "revenue_by_day": by_day,
            "top_products": top_products,
            "ingredient_usage": ingredient_usage,
        }

    def list_promotions(self) -> List[Dict[str, Any]]:
        return self._all("SELECT * FROM promotions ORDER BY promotion_id")

    def toggle_promotion(self, promotion_id: int, is_active: bool) -> Dict[str, Any] | None:
        with self.conn:
            cur = self.conn.execute(
                "UPDATE promotions SET is_active = ? WHERE promotion_id = ?",
                (1 if is_active else 0, promotion_id),
            )
        if cur.rowcount == 0:
            return None
        return self._one("SELECT * FROM promotions WHERE promotion_id = ?", (promotion_id,))

    def list_employees(self) -> List[Dict[str, Any]]:
        return self._all(
            "SELECT employee_id, username, full_name, role, is_active, created_at "
            "FROM employees ORDER BY employee_id"
        )
