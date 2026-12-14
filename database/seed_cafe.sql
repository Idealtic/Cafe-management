PRAGMA foreign_keys = ON;

BEGIN TRANSACTION;

-- 1. Nhân viên 3 vai trò (mật khẩu băm PBKDF2-HMAC-SHA256 kèm salt riêng từng tài khoản)
INSERT INTO employees (employee_id, username, password_hash, full_name, role, is_active) VALUES
(1, 'manager01', 'pbkdf2_sha256$200000$05cfdb30f78ddaa30f9b90c26014fc9d$2e4d2e6c18df411b2fdaba64cb2831b0f9138efcc51696ec0a30a2aa35d47c51', 'Nguyễn Văn Hoàng (Quản lý)', 'MANAGER', 1),
(2, 'cashier01', 'pbkdf2_sha256$200000$4e2e811bc8d78dd6ce528ad7512a4930$1f51301265ed14adab5c6458dfa2425c0b4a427af463eba8841db0f51b993f31', 'Trần Thị Chi (Thu ngân)',   'CASHIER', 1),
(3, 'barista01', 'pbkdf2_sha256$200000$227a196ee0a313d9519ad97b9286fba7$93273645d504aca3d006486caacd0708754c5a0c72e700d178cb7de4b8175bf2', 'Lê Minh Phú (Pha chế)',     'BARISTA', 1),
(4, 'cashier02', 'pbkdf2_sha256$200000$8f260e7e0442199acc929b4ed5b83b88$72b2fa861f19c520694917da4a22fc2a9cef2da591bc1dc1f1b96405da7d4c26', 'Hoàng Minh Sơn (Thu ngân)', 'CASHIER', 1);

-- 2. Khách hàng (Bắt buộc customer_id = 1 là C00 Khách Vãng Lai)
INSERT INTO customers (customer_id, customer_code, full_name, phone, loyalty_points, customer_type) VALUES
(1, 'C00', 'Khách Vãng Lai', NULL, 0, 'WALK_IN'),
(2, 'KH001', 'Phạm Tuấn Anh', '0912345678', 45, 'MEMBER'),
(3, 'KH002', 'Đỗ Thu Hà', '0987654321', 120, 'VIP');

-- 3. Bàn phục vụ tại quán
INSERT INTO cafe_tables (table_id, table_code, area_name, capacity, status) VALUES
(1, 'T01', 'Tầng 1 - Trong nhà', 2, 'AVAILABLE'),
(2, 'T02', 'Tầng 1 - Trong nhà', 4, 'AVAILABLE'),
(3, 'T03', 'Tầng 1 - Cửa sổ',    2, 'OCCUPIED'),
(4, 'T04', 'Tầng 2 - Ban công',  4, 'AVAILABLE'),
(5, 'T05', 'Tầng 2 - Nhóm lớn',  6, 'AVAILABLE');

-- 4. Danh mục thực đơn
INSERT INTO categories (category_id, name, display_order, is_active) VALUES
(1, 'Cà phê Truyền thống & Máy', 1, 1),
(2, 'Trà Trái Cây & Trà Sữa',    2, 1),
(3, 'Bánh Ngọt & Ăn Nhẹ',        3, 1),
(4, 'Topping Thêm',              4, 1);

-- 5. Sản phẩm & Topping (base_price là giá size S hoặc STD)
INSERT INTO products (product_id, category_id, sku, name, base_price, is_topping, is_available, is_active) VALUES
(1, 1, 'CF-DEN',  'Cà phê Đen Đá',         25000, 0, 1, 1),
(2, 1, 'CF-SUA',  'Cà phê Sữa Đá',         29000, 0, 1, 1),
(3, 1, 'CF-BAC',  'Bạc Xỉu Đá',            32000, 0, 1, 1),
(4, 2, 'TR-DAO',  'Trà Đào Cam Sả',        39000, 0, 1, 1),
(5, 2, 'TR-SUA',  'Trà Sữa Trân Châu',     35000, 0, 1, 1),
(6, 3, 'BN-CROI', 'Bánh Sừng Bò Bơ Pháp',  28000, 0, 1, 1),
(7, 4, 'TP-TC',   'Trân châu Đường đen',    7000, 1, 1, 1),
(8, 4, 'TP-KEM',  'Kem Cheese Macchiato',  10000, 1, 1, 1);

-- 6. Nguyên liệu kho
INSERT INTO ingredients (ingredient_id, code, name, unit, stock_qty, min_threshold) VALUES
(1, 'ING-CF',   'Hạt cà phê rang xay Robusta/Arabica', 'g',   5000, 800),
(2, 'ING-SD',   'Sữa đặc có đường',                    'ml',  4000, 600),
(3, 'ING-ST',   'Sữa tươi thanh trùng không đường',    'ml',  6000, 1000),
(4, 'ING-TRA',  'Cốt trà đen / trà ô long',            'ml',  5000, 800),
(5, 'ING-DAO',  'Đào ngâm miếng & Syrup đào',          'g',   1500, 300),
(6, 'ING-TC',   'Trân châu đen nấu sẵn',               'g',    180, 250), -- Đang dưới ngưỡng min_threshold để test cảnh báo
(7, 'ING-KEM',  'Bột kem béo & Cream cheese',          'g',   1200, 200),
(8, 'ING-CROI', 'Bánh Croissant đông lạnh',            'pcs',   24,   5);

-- 7. Định lượng BOM (recipe_items)
-- Cà phê Đen Đá (size S, M, L)
INSERT INTO recipe_items (product_id, ingredient_id, size_code, quantity_required, note) VALUES
(1, 1, 'S', 20, 'Shot espresso đơn'),
(1, 1, 'M', 28, 'Shot vừa'),
(1, 1, 'L', 35, 'Double shot'),
-- Cà phê Sữa Đá
(2, 1, 'S', 20, NULL), (2, 2, 'S', 30, NULL),
(2, 1, 'M', 28, NULL), (2, 2, 'M', 40, NULL),
(2, 1, 'L', 35, NULL), (2, 2, 'L', 50, NULL),
-- Bạc Xỉu Đá
(3, 1, 'S', 15, NULL), (3, 2, 'S', 35, NULL), (3, 3, 'S', 90, NULL),
(3, 1, 'M', 20, NULL), (3, 2, 'M', 45, NULL), (3, 3, 'M', 120, NULL),
(3, 1, 'L', 25, NULL), (3, 2, 'L', 55, NULL), (3, 3, 'L', 150, NULL),
-- Trà Đào Cam Sả
(4, 4, 'S', 120, NULL), (4, 5, 'S', 45, NULL),
(4, 4, 'M', 160, NULL), (4, 5, 'M', 60, NULL),
(4, 4, 'L', 200, NULL), (4, 5, 'L', 75, NULL),
-- Trà Sữa Trân Châu
(5, 4, 'S', 100, NULL), (5, 3, 'S', 80, NULL), (5, 6, 'S', 35, NULL),
(5, 4, 'M', 130, NULL), (5, 3, 'M', 110, NULL), (5, 6, 'M', 45, NULL),
(5, 4, 'L', 160, NULL), (5, 3, 'L', 140, NULL), (5, 6, 'L', 55, NULL),
-- Bánh Sừng Bò (STD)
(6, 8, 'STD', 1, '1 bánh/phần'),
-- Topping (STD)
(7, 6, 'STD', 40, '1 vá trân châu'),
(8, 7, 'STD', 35, '1 lớp kem cheese');

-- 8. Mã khuyến mãi
INSERT INTO promotions (promotion_id, voucher_code, name, discount_type, discount_value, min_order_amount, valid_from, valid_to, max_usage, used_count, is_active) VALUES
(1, 'CAFE10',   'Giảm 10% cho đơn từ 60.000đ',  'PERCENT', 10,    60000, '2026-01-01 00:00:00', '2026-12-31 23:59:59', 500, 12, 1),
(2, 'WELCOME15','Giảm thẳng 15.000đ đơn 80k',   'FIXED',   15000, 80000, '2026-01-01 00:00:00', '2026-12-31 23:59:59', 200, 5,  1);

-- 9. Ca làm việc mẫu: 1 ca CLOSED (hôm qua) + 1 ca OPEN (hiện tại)
INSERT INTO shifts (shift_id, opened_by, closed_by, opened_at, closed_at, opening_cash, expected_cash, actual_cash, variance, status, note) VALUES
(1, 2, 1, '2026-12-09 07:00:00', '2026-12-09 15:00:00', 1000000, 1450000, 1450000, 0, 'CLOSED', 'Ca sáng 09/12 khớp quỹ'),
(2, 2, NULL, '2026-12-10 07:00:00', NULL, 1000000, NULL, NULL, NULL, 'OPEN', 'Ca sáng 10/12 đang hoạt động');

-- 10. Lịch sử nhập kho ban đầu & 2 đơn hàng mẫu
INSERT INTO inventory_transactions (tx_id, ingredient_id, order_id, employee_id, tx_type, qty_change, note, created_at) VALUES
(1, 1, NULL, 1, 'RESTOCK', 5000, 'Nhập kho đầu kỳ hạt cà phê', '2026-12-09 06:45:00'),
(2, 6, NULL, 1, 'RESTOCK', 250,  'Nhập trân châu đen sáng 10/12', '2026-12-10 06:50:00');

-- Đơn 1: Thuộc ca 1 đã CLOSED (dùng để test Trigger khóa sửa đơn ca CLOSED)
INSERT INTO orders (order_id, shift_id, employee_id, customer_id, table_id, promotion_id, order_code, order_type, payment_status, status, subtotal_amount, discount_amount, points_earned, points_redeemed, vat_rate, final_amount, created_at) VALUES
(1, 1, 2, 2, 1, NULL, 'ORD-20261209-001', 'DINE_IN', 'PAID', 'SERVED', 68000, 0, 6, 0, 0.08, 73440, '2026-12-09 09:15:00');

INSERT INTO order_items (order_item_id, order_id, product_id, parent_order_item_id, quantity, size_code, sugar_level, ice_level, unit_price_at_order, discount_rate_at_order, item_status) VALUES
(1, 1, 2, NULL, 2, 'M', '70%', '100%', 34000, 0, 'SERVED');

INSERT INTO payments (payment_id, order_id, method, amount, status, paid_at) VALUES
(1, 1, 'CASH', 73440, 'SUCCESS', '2026-12-09 09:15:30');

-- Đơn 2: Đơn nháp UNPAID tại bàn T03 trong ca 2 đang OPEN (sẵn sàng để test thanh toán ACID)
INSERT INTO orders (order_id, shift_id, employee_id, customer_id, table_id, promotion_id, order_code, order_type, payment_status, status, subtotal_amount, discount_amount, points_earned, points_redeemed, vat_rate, final_amount, created_at) VALUES
(2, 2, 2, 3, 3, NULL, 'ORD-20261210-001', 'DINE_IN', 'UNPAID', 'NEW', 86000, 0, 0, 0, 0.08, 92880, '2026-12-10 15:30:00');

INSERT INTO order_items (order_item_id, order_id, product_id, parent_order_item_id, quantity, size_code, sugar_level, ice_level, unit_price_at_order, discount_rate_at_order, item_status) VALUES
(2, 2, 4, NULL, 1, 'M', '100%', '70%',  44000, 0, 'PENDING'),
(3, 2, 5, NULL, 1, 'S', '70%',  '100%', 35000, 0, 'PENDING'),
(4, 2, 7, 3,    1, 'STD', '100%', '100%', 7000, 0, 'PENDING'); -- Topping trân châu gắn vào order_item_id = 3

COMMIT;
