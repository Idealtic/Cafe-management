PRAGMA foreign_keys = ON;

-- ============================================================================
-- KỊCH BẢN A: GIAO DỊCH THANH TOÁN PAY-FIRST ACID (UC-06) CHO ĐƠN #2
-- Đơn #2 gồm: 1 Trà Đào size M (60g đào, 160ml trà) + 1 Trà Sữa size S (100ml trà, 80ml sữa tươi, 35g trân châu)
--             + 1 Topping Trân châu STD (40g trân châu) => Tổng trân châu cần = 75g (tồn hiện tại = 180g -> ĐỦ)
-- ============================================================================
BEGIN IMMEDIATE;

CREATE TEMP VIEW checkout_bom AS
SELECT r.ingredient_id, SUM(r.quantity_required * oi.quantity) AS needed
FROM order_items oi JOIN recipe_items r
  ON r.product_id = oi.product_id AND r.size_code = oi.size_code
WHERE oi.order_id = 2 GROUP BY r.ingredient_id;

-- Một lệnh INSERT kích hoạt toàn bộ nghiệp vụ. Nếu lệnh thất bại và trình
-- chạy tiếp tục, các câu lệnh sau đó chỉ dọn đối tượng tạm và đọc kết quả.
CREATE TEMP TABLE checkout_request (order_id INTEGER CHECK (order_id = 2));
CREATE TEMP TRIGGER checkout_sample BEFORE INSERT ON checkout_request
BEGIN
    SELECT RAISE(ROLLBACK, 'Đơn mẫu không hợp lệ')
    WHERE NOT EXISTS (
        SELECT 1 FROM orders o JOIN shifts s USING (shift_id)
        WHERE o.order_id = NEW.order_id AND o.order_code = 'ORD-20261210-001'
          AND o.status = 'NEW' AND o.payment_status = 'UNPAID' AND s.status = 'OPEN'
          AND o.customer_id = 3 AND o.final_amount = 92880
    );
    SELECT RAISE(ROLLBACK, 'Đơn mẫu thiếu công thức hoặc có món ngừng bán')
    WHERE NOT EXISTS (SELECT 1 FROM order_items WHERE order_id = NEW.order_id)
       OR EXISTS (
           SELECT 1 FROM order_items oi JOIN products p USING (product_id)
           WHERE oi.order_id = NEW.order_id
             AND (NOT p.is_active OR NOT p.is_available OR NOT EXISTS (
                 SELECT 1 FROM recipe_items r
                 WHERE r.product_id = oi.product_id AND r.size_code = oi.size_code
             ))
       );

    UPDATE ingredients
    SET stock_qty = stock_qty - (SELECT needed FROM checkout_bom b WHERE b.ingredient_id = ingredients.ingredient_id),
        updated_at = datetime('now', 'localtime')
    WHERE EXISTS (SELECT 1 FROM checkout_bom b
                  WHERE b.ingredient_id = ingredients.ingredient_id AND ingredients.stock_qty >= b.needed);
    SELECT RAISE(ROLLBACK, 'Không đủ kho')
    WHERE changes() <> (SELECT COUNT(*) FROM checkout_bom);

    INSERT INTO inventory_transactions (ingredient_id, order_id, employee_id, tx_type, qty_change, note)
    SELECT ingredient_id, NEW.order_id, 2, 'DEDUCT', -needed, 'Xuất kho theo BOM đơn ORD-20261210-001'
    FROM checkout_bom;
    UPDATE payments SET status = 'FAILED' WHERE order_id = NEW.order_id AND status = 'PENDING';
    INSERT INTO payments (order_id, method, amount, status, paid_at)
    VALUES (NEW.order_id, 'CASH', 92880, 'SUCCESS', datetime('now', 'localtime'));
    UPDATE orders SET payment_status = 'PAID', status = 'PENDING', points_earned = 9,
        updated_at = datetime('now', 'localtime') WHERE order_id = NEW.order_id AND payment_status = 'UNPAID';
    SELECT RAISE(ROLLBACK, 'Không chốt được đơn mẫu') WHERE changes() <> 1;
    UPDATE customers SET loyalty_points = loyalty_points + 9 WHERE customer_id = 3;
    SELECT RAISE(ROLLBACK, 'Không cộng được điểm cho khách hàng') WHERE changes() <> 1;
END;

INSERT INTO checkout_request VALUES (2);
DROP TABLE IF EXISTS temp.checkout_request;
DROP VIEW IF EXISTS temp.checkout_bom;
COMMIT;

-- Kiểm tra kết quả sau COMMIT:
SELECT ingredient_id, code, stock_qty, min_threshold FROM ingredients WHERE ingredient_id IN (3, 4, 5, 6);
SELECT order_id, order_code, payment_status, status, points_earned FROM orders WHERE order_id = 2;

-- ============================================================================
-- KỊCH BẢN B: KIỂM CHỨNG RÀNG BUỘC CHẶN TỒN KHO ÂM (CHECK stock_qty >= 0)
-- Câu lệnh dưới đây sẽ báo lỗi: "CHECK constraint failed: stock_qty >= 0"
-- ============================================================================
-- UPDATE ingredients SET stock_qty = stock_qty - 500 WHERE ingredient_id = 6;

-- ============================================================================
-- KỊCH BẢN C: KIỂM CHỨNG TRIGGER KHÓA SỬA ĐƠN THUỘC CA ĐÃ CLOSED (shift_id = 1)
-- Câu lệnh dưới đây sẽ bị Trigger chặn: "ERR_SHIFT_CLOSED: Khong the cap nhat don hang thuoc ca da CLOSED."
-- ============================================================================
-- UPDATE orders SET final_amount = 0 WHERE order_id = 1;
