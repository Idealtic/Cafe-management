"""ReadOnlyAnalyticsRepository (Hoàng — M7): CHỈ ĐỌC (SELECT-only, NFR-02).

Kết nối được mở bằng mode=ro + PRAGMA query_only = ON, đảm bảo tuyệt đối
AIAssistantSubsystem không thể ghi/sửa/xóa CSDL và không dùng bảng AIChatLog.
"""
from __future__ import annotations

import sqlite3
from typing import Any, Dict, List

from demo.repositories import sales_queries


class ReadOnlyAnalyticsRepository:
    def __init__(self, ro_conn: sqlite3.Connection):
        self.conn = ro_conn

    def _all(self, sql: str, params: tuple = ()) -> List[Dict[str, Any]]:
        return [dict(r) for r in self.conn.execute(sql, params).fetchall()]

    def get_revenue_summary(self, date_from: str, date_to: str) -> Dict[str, Any]:
        d_from = f"{date_from} 00:00:00"
        d_to = f"{date_to} 23:59:59"
        return sales_queries.revenue_summary(self.conn, d_from, d_to)

    def get_top_products(self, date_from: str, date_to: str, limit: int = 5) -> List[Dict[str, Any]]:
        d_from = f"{date_from} 00:00:00"
        d_to = f"{date_to} 23:59:59"
        return sales_queries.top_products(self.conn, d_from, d_to, limit)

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
