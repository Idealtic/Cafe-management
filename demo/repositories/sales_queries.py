"""Truy vấn dùng chung cho báo cáo và trợ lý chỉ đọc."""
import sqlite3


# paid_at giữ nguyên khi hoàn tiền. Void là lần cập nhật cuối của đơn.
_RECEIPTS = """
    WITH receipts AS (
        SELECT order_id, MIN(paid_at) AS collected_at
        FROM payments
        WHERE status IN ('SUCCESS', 'REFUNDED') AND paid_at IS NOT NULL
        GROUP BY order_id
    ), events AS (
        SELECT o.order_id, r.collected_at AS at_time, 1 AS direction,
               o.final_amount, o.discount_amount
        FROM receipts r JOIN orders o USING (order_id)
        WHERE o.payment_status IN ('PAID', 'REFUNDED')
        UNION ALL
        SELECT o.order_id, o.updated_at, -1, -o.final_amount, 0
        FROM receipts r JOIN orders o USING (order_id)
        WHERE o.payment_status = 'REFUNDED' AND o.status = 'VOIDED'
    )
"""


def revenue_summary(conn: sqlite3.Connection, start: str, end: str) -> dict:
    row = conn.execute(_RECEIPTS + """
        SELECT COUNT(*) FILTER (WHERE direction = 1) AS paid_orders,
               COALESCE(SUM(final_amount), 0) AS total_revenue,
               COALESCE(SUM(discount_amount), 0) AS total_discount,
               COALESCE(ROUND(AVG(final_amount) FILTER (WHERE direction = 1)), 0) AS avg_order_value,
               COUNT(*) FILTER (WHERE direction = -1) AS voided_orders,
               (SELECT COUNT(*) FROM orders WHERE status = 'CANCELLED'
                  AND updated_at BETWEEN :start AND :end) AS cancelled_orders,
               (SELECT COUNT(*) FROM orders WHERE status = 'NEW' AND payment_status = 'UNPAID'
                  AND created_at BETWEEN :start AND :end) AS open_draft_orders
        FROM events WHERE at_time BETWEEN :start AND :end
    """, {"start": start, "end": end}).fetchone()
    return dict(row)


def revenue_by_day(conn: sqlite3.Connection, start: str, end: str) -> list[dict]:
    rows = conn.execute(_RECEIPTS + """
        SELECT substr(at_time, 1, 10) AS day,
               COUNT(*) FILTER (WHERE direction = 1) AS orders_count,
               ROUND(SUM(final_amount)) AS revenue
        FROM events WHERE at_time BETWEEN ? AND ?
        GROUP BY day ORDER BY day DESC
    """, (start, end))
    return [dict(row) for row in rows]


def top_products(conn: sqlite3.Connection, start: str, end: str, limit: int) -> list[dict]:
    rows = conn.execute(_RECEIPTS + """
        SELECT p.product_id, p.sku, p.name, p.is_topping,
               SUM(oi.quantity * e.direction) AS total_qty,
               ROUND(SUM(oi.quantity * oi.unit_price_at_order * e.direction)) AS gross_sales
        FROM events e JOIN order_items oi USING (order_id)
        JOIN products p USING (product_id)
        WHERE e.at_time BETWEEN ? AND ?
        GROUP BY p.product_id
        HAVING SUM(oi.quantity * e.direction) > 0
        ORDER BY total_qty DESC, gross_sales DESC, p.product_id LIMIT ?
    """, (start, end, limit))
    return [dict(row) for row in rows]
