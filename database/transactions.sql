PRAGMA foreign_keys = ON;

-- ============================================================================
-- KỊCH BẢN A: GIAO DỊCH THANH TOÁN PAY-FIRST ACID (UC-06) CHO ĐƠN #2
-- Đơn #2 gồm: 1 Trà Đào size M (60g đào, 160ml trà) + 1 Trà Sữa size S (100ml trà, 80ml sữa tươi, 35g trân châu)
--             + 1 Topping Trân châu STD (40g trân châu) => Tổng trân châu cần = 75g (tồn hiện tại = 180g -> ĐỦ)
-- ============================================================================
BEGIN IMMEDIATE;

-- 1. Trừ kho nguyên tử theo BOM (chỉ thành công khi stock_qty >= lượng cần)
UPDATE ingredients
SET stock_qty = stock_qty - 260, updated_at = datetime('now', 'localtime')
WHERE ingredient_id = 4 AND stock_qty >= 260; -- Cốt trà (160 + 100)

UPDATE ingredients
SET stock_qty = stock_qty - 60, updated_at = datetime('now', 'localtime')
WHERE ingredient_id = 5 AND stock_qty >= 60;  -- Đào ngâm (size M = 60g)

UPDATE ingredients
SET stock_qty = stock_qty - 80, updated_at = datetime('now', 'localtime')
WHERE ingredient_id = 3 AND stock_qty >= 80;  -- Sữa tươi

UPDATE ingredients
SET stock_qty = stock_qty - 75, updated_at = datetime('now', 'localtime')
WHERE ingredient_id = 6 AND stock_qty >= 75;  -- Trân châu đen (35 + 40 = 75g; 180 - 75 = 105g)

-- 2. Ghi nhật ký xuất kho (DEDUCT)
INSERT INTO inventory_transactions (ingredient_id, order_id, employee_id, tx_type, qty_change, note) VALUES
(4, 2, 2, 'DEDUCT', -260, 'Xuất kho theo BOM đơn ORD-20261210-001'),
(5, 2, 2, 'DEDUCT', -60,  'Xuất kho theo BOM đơn ORD-20261210-001'),
(3, 2, 2, 'DEDUCT', -80,  'Xuất kho theo BOM đơn ORD-20261210-001'),
(6, 2, 2, 'DEDUCT', -75,  'Xuất kho theo BOM đơn ORD-20261210-001');

-- 3. Ghi nhận giao dịch thanh toán & chuyển trạng thái đơn sang PAID / PENDING (đẩy sang KDS)
INSERT INTO payments (order_id, method, amount, status, paid_at)
VALUES (2, 'CASH', 92880, 'SUCCESS', datetime('now', 'localtime'));

UPDATE orders
SET payment_status = 'PAID',
    status         = 'PENDING',
    points_earned  = 9,
    updated_at     = datetime('now', 'localtime')
WHERE order_id = 2 AND payment_status = 'UNPAID';

-- 4. Cộng điểm khách hàng thành viên (customer_id = 3 != C00)
UPDATE customers
SET loyalty_points = loyalty_points + 9
WHERE customer_id = 3;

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
