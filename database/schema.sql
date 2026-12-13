PRAGMA foreign_keys = ON;

-- Xóa các bảng cũ theo thứ tự phụ thuộc khóa ngoại nếu chạy lại từ đầu
DROP TABLE IF EXISTS shift_close_counts;
DROP TABLE IF EXISTS order_requests;
DROP TABLE IF EXISTS inventory_transactions;
DROP TABLE IF EXISTS recipe_items;
DROP TABLE IF EXISTS order_items;
DROP TABLE IF EXISTS payments;
DROP TABLE IF EXISTS orders;
DROP TABLE IF EXISTS promotions;
DROP TABLE IF EXISTS ingredients;
DROP TABLE IF EXISTS products;
DROP TABLE IF EXISTS categories;
DROP TABLE IF EXISTS cafe_tables;
DROP TABLE IF EXISTS customers;
DROP TABLE IF EXISTS shifts;
DROP TABLE IF EXISTS employees;

-- 1. Employees (Single-Table Inheritance: CASHIER, BARISTA, MANAGER)
CREATE TABLE employees (
    employee_id   INTEGER PRIMARY KEY AUTOINCREMENT,
    username      TEXT    NOT NULL UNIQUE,
    password_hash TEXT    NOT NULL,
    full_name     TEXT    NOT NULL,
    role          TEXT    NOT NULL CHECK (role IN ('CASHIER', 'BARISTA', 'MANAGER')),
    is_active     INTEGER NOT NULL DEFAULT 1 CHECK (is_active IN (0, 1)),
    created_at    TEXT    NOT NULL DEFAULT (datetime('now', 'localtime'))
);

-- 2. Shifts
CREATE TABLE shifts (
    shift_id      INTEGER PRIMARY KEY AUTOINCREMENT,
    opened_by     INTEGER NOT NULL,
    closed_by     INTEGER NULL,
    opened_at     TEXT    NOT NULL DEFAULT (datetime('now', 'localtime')),
    closed_at     TEXT    NULL,
    opening_cash  REAL    NOT NULL DEFAULT 0 CHECK (opening_cash >= 0),
    expected_cash REAL    NULL,
    actual_cash   REAL    NULL CHECK (actual_cash IS NULL OR actual_cash >= 0),
    variance      REAL    NULL,
    status        TEXT    NOT NULL DEFAULT 'OPEN' CHECK (status IN ('OPEN', 'CLOSED')),
    note          TEXT    NULL,
    created_at    TEXT    NOT NULL DEFAULT (datetime('now', 'localtime')),
    FOREIGN KEY (opened_by) REFERENCES employees(employee_id) ON DELETE RESTRICT,
    FOREIGN KEY (closed_by) REFERENCES employees(employee_id) ON DELETE RESTRICT
);

-- Đảm bảo duy nhất tối đa 1 ca OPEN tại mọi thời điểm (chống race condition mở 2 ca song song)
CREATE UNIQUE INDEX idx_shifts_single_open ON shifts(status) WHERE status = 'OPEN';

CREATE TABLE IF NOT EXISTS shift_close_counts (
    shift_id INTEGER PRIMARY KEY REFERENCES shifts(shift_id),
    count_id TEXT NOT NULL,
    counted_by INTEGER NOT NULL REFERENCES employees(employee_id),
    actual_cash REAL NOT NULL CHECK (actual_cash >= 0),
    expected_cash REAL NOT NULL,
    note TEXT NOT NULL
);

-- 3. Customers (Mặc định customer_id = 1, customer_code = 'C00' Khách Vãng Lai)
CREATE TABLE customers (
    customer_id    INTEGER PRIMARY KEY AUTOINCREMENT,
    customer_code  TEXT    NOT NULL UNIQUE,
    full_name      TEXT    NOT NULL,
    phone          TEXT    NULL UNIQUE,
    loyalty_points INTEGER NOT NULL DEFAULT 0 CHECK (loyalty_points >= 0),
    customer_type  TEXT    NOT NULL DEFAULT 'MEMBER' CHECK (customer_type IN ('WALK_IN', 'MEMBER', 'VIP')),
    created_at     TEXT    NOT NULL DEFAULT (datetime('now', 'localtime'))
);

-- 4. CafeTables
CREATE TABLE cafe_tables (
    table_id   INTEGER PRIMARY KEY AUTOINCREMENT,
    table_code TEXT    NOT NULL UNIQUE,
    area_name  TEXT    NOT NULL,
    capacity   INTEGER NOT NULL CHECK (capacity > 0),
    status     TEXT    NOT NULL DEFAULT 'AVAILABLE' CHECK (status IN ('AVAILABLE', 'OCCUPIED'))
);

-- 5. Categories
CREATE TABLE categories (
    category_id   INTEGER PRIMARY KEY AUTOINCREMENT,
    name          TEXT    NOT NULL UNIQUE,
    display_order INTEGER NOT NULL DEFAULT 0,
    is_active     INTEGER NOT NULL DEFAULT 1 CHECK (is_active IN (0, 1))
);

-- 6. Products (base_price là giá chuẩn size S hoặc STD; phụ thu: S/STD +0đ, M +5.000đ, L +10.000đ)
CREATE TABLE products (
    product_id   INTEGER PRIMARY KEY AUTOINCREMENT,
    category_id  INTEGER NOT NULL,
    sku          TEXT    NOT NULL UNIQUE,
    name         TEXT    NOT NULL,
    base_price   REAL    NOT NULL CHECK (base_price >= 0),
    is_topping   INTEGER NOT NULL DEFAULT 0 CHECK (is_topping IN (0, 1)),
    is_available INTEGER NOT NULL DEFAULT 1 CHECK (is_available IN (0, 1)),
    is_active    INTEGER NOT NULL DEFAULT 1 CHECK (is_active IN (0, 1)),
    FOREIGN KEY (category_id) REFERENCES categories(category_id) ON DELETE RESTRICT
);

-- 7. Promotions
CREATE TABLE promotions (
    promotion_id     INTEGER PRIMARY KEY AUTOINCREMENT,
    voucher_code     TEXT    NOT NULL UNIQUE,
    name             TEXT    NOT NULL,
    discount_type    TEXT    NOT NULL CHECK (discount_type IN ('PERCENT', 'FIXED')),
    discount_value   REAL    NOT NULL CHECK (discount_value > 0),
    min_order_amount REAL    NOT NULL DEFAULT 0 CHECK (min_order_amount >= 0),
    valid_from       TEXT    NOT NULL,
    valid_to         TEXT    NOT NULL,
    max_usage        INTEGER NULL CHECK (max_usage IS NULL OR max_usage > 0),
    used_count       INTEGER NOT NULL DEFAULT 0 CHECK (used_count >= 0),
    is_active        INTEGER NOT NULL DEFAULT 1 CHECK (is_active IN (0, 1))
);

-- 8. Orders
CREATE TABLE orders (
    order_id        INTEGER PRIMARY KEY AUTOINCREMENT,
    shift_id        INTEGER NOT NULL,
    employee_id     INTEGER NOT NULL,
    customer_id     INTEGER NOT NULL DEFAULT 1,
    table_id        INTEGER NULL,
    promotion_id    INTEGER NULL,
    version         INTEGER NOT NULL DEFAULT 1,
    order_code      TEXT    NOT NULL UNIQUE,
    order_type      TEXT    NOT NULL CHECK (order_type IN ('DINE_IN', 'TAKEAWAY')),
    payment_status  TEXT    NOT NULL DEFAULT 'UNPAID' CHECK (payment_status IN ('UNPAID', 'PAID', 'REFUNDED')),
    status          TEXT    NOT NULL DEFAULT 'NEW' CHECK (status IN ('NEW', 'PENDING', 'PREPARING', 'READY', 'SERVED', 'CANCELLED', 'VOIDED')),
    subtotal_amount REAL    NOT NULL DEFAULT 0 CHECK (subtotal_amount >= 0),
    discount_amount REAL    NOT NULL DEFAULT 0 CHECK (discount_amount >= 0),
    points_earned   INTEGER NOT NULL DEFAULT 0 CHECK (points_earned >= 0),
    points_redeemed INTEGER NOT NULL DEFAULT 0 CHECK (points_redeemed >= 0),
    vat_rate        REAL    NOT NULL DEFAULT 0.08 CHECK (vat_rate >= 0),
    final_amount    REAL    NOT NULL DEFAULT 0 CHECK (final_amount >= 0),
    void_reason     TEXT    NULL,
    created_at      TEXT    NOT NULL DEFAULT (datetime('now', 'localtime')),
    updated_at      TEXT    NOT NULL DEFAULT (datetime('now', 'localtime')),
    FOREIGN KEY (shift_id)     REFERENCES shifts(shift_id)         ON DELETE RESTRICT,
    FOREIGN KEY (employee_id)  REFERENCES employees(employee_id)   ON DELETE RESTRICT,
    FOREIGN KEY (customer_id)  REFERENCES customers(customer_id)   ON DELETE RESTRICT,
    FOREIGN KEY (table_id)     REFERENCES cafe_tables(table_id)    ON DELETE RESTRICT,
    FOREIGN KEY (promotion_id) REFERENCES promotions(promotion_id) ON DELETE RESTRICT
);

CREATE TABLE IF NOT EXISTS order_requests (
    employee_id INTEGER NOT NULL REFERENCES employees(employee_id),
    request_id TEXT NOT NULL,
    request_body TEXT NOT NULL,
    response_body TEXT NOT NULL,
    PRIMARY KEY (employee_id, request_id)
);

-- 9. Payments
CREATE TABLE payments (
    payment_id  INTEGER PRIMARY KEY AUTOINCREMENT,
    order_id    INTEGER NOT NULL,
    method      TEXT    NOT NULL CHECK (method IN ('CASH', 'VIETQR')),
    amount      REAL    NOT NULL CHECK (amount > 0),
    status      TEXT    NOT NULL DEFAULT 'PENDING' CHECK (status IN ('PENDING', 'SUCCESS', 'FAILED', 'REFUNDED')),
    gateway_ref TEXT    NULL,
    paid_at     TEXT    NULL,
    created_at  TEXT    NOT NULL DEFAULT (datetime('now', 'localtime')),
    FOREIGN KEY (order_id) REFERENCES orders(order_id) ON DELETE RESTRICT
);

-- 10. Ingredients
CREATE TABLE ingredients (
    ingredient_id INTEGER PRIMARY KEY AUTOINCREMENT,
    code          TEXT    NOT NULL UNIQUE,
    name          TEXT    NOT NULL,
    unit          TEXT    NOT NULL CHECK (unit IN ('g', 'ml', 'pcs')),
    stock_qty     REAL    NOT NULL DEFAULT 0 CHECK (stock_qty >= 0),
    min_threshold REAL    NOT NULL DEFAULT 0 CHECK (min_threshold >= 0),
    updated_at    TEXT    NOT NULL DEFAULT (datetime('now', 'localtime'))
);

-- 11. OrderItems (Liên kết N-N Order - Product & đệ quy Topping)
CREATE TABLE order_items (
    order_item_id          INTEGER PRIMARY KEY AUTOINCREMENT,
    order_id               INTEGER NOT NULL,
    product_id             INTEGER NOT NULL,
    parent_order_item_id   INTEGER NULL,
    quantity               INTEGER NOT NULL CHECK (quantity > 0),
    size_code              TEXT    NOT NULL CHECK (size_code IN ('S', 'M', 'L', 'STD')),
    sugar_level            TEXT    NOT NULL DEFAULT '100%',
    ice_level              TEXT    NOT NULL DEFAULT '100%',
    unit_price_at_order    REAL    NOT NULL CHECK (unit_price_at_order >= 0),
    discount_rate_at_order REAL    NOT NULL DEFAULT 0 CHECK (discount_rate_at_order >= 0),
    item_status            TEXT    NOT NULL DEFAULT 'PENDING' CHECK (item_status IN ('PENDING', 'PREPARING', 'READY', 'SERVED', 'CANCELLED')),
    note                   TEXT    NULL,
    FOREIGN KEY (order_id)             REFERENCES orders(order_id)           ON DELETE CASCADE,
    FOREIGN KEY (product_id)           REFERENCES products(product_id)       ON DELETE RESTRICT,
    FOREIGN KEY (parent_order_item_id) REFERENCES order_items(order_item_id) ON DELETE CASCADE
);

-- 12. RecipeItems (BOM theo size)
CREATE TABLE recipe_items (
    product_id        INTEGER NOT NULL,
    ingredient_id     INTEGER NOT NULL,
    size_code         TEXT    NOT NULL CHECK (size_code IN ('S', 'M', 'L', 'STD')),
    quantity_required REAL    NOT NULL CHECK (quantity_required > 0),
    note              TEXT    NULL,
    PRIMARY KEY (product_id, ingredient_id, size_code),
    FOREIGN KEY (product_id)    REFERENCES products(product_id)       ON DELETE CASCADE,
    FOREIGN KEY (ingredient_id) REFERENCES ingredients(ingredient_id) ON DELETE RESTRICT
);

-- 13. InventoryTransactions
CREATE TABLE inventory_transactions (
    tx_id         INTEGER PRIMARY KEY AUTOINCREMENT,
    ingredient_id INTEGER NOT NULL,
    order_id      INTEGER NULL,
    employee_id   INTEGER NOT NULL,
    tx_type       TEXT    NOT NULL CHECK (tx_type IN ('RESTOCK', 'DEDUCT', 'ADJUST', 'REFUND_RESTOCK')),
    qty_change    REAL    NOT NULL,
    note          TEXT    NULL,
    created_at    TEXT    NOT NULL DEFAULT (datetime('now', 'localtime')),
    FOREIGN KEY (ingredient_id) REFERENCES ingredients(ingredient_id) ON DELETE RESTRICT,
    FOREIGN KEY (order_id)      REFERENCES orders(order_id)           ON DELETE RESTRICT,
    FOREIGN KEY (employee_id)   REFERENCES employees(employee_id)     ON DELETE RESTRICT
);

-- ==================== 4 INDEX CHUYÊN BIỆT ====================
CREATE INDEX idx_orders_created_status    ON orders(created_at, payment_status, status);
CREATE INDEX idx_orders_shift_status      ON orders(shift_id, payment_status, status);
CREATE INDEX idx_order_items_order_id     ON order_items(order_id);
CREATE INDEX idx_inv_tx_ingredient_date   ON inventory_transactions(ingredient_id, created_at);

-- ==================== TRIGGER KHÓA CA ĐÃ ĐÓNG ====================
CREATE TRIGGER trg_block_order_update_closed_shift
BEFORE UPDATE ON orders
FOR EACH ROW
WHEN (SELECT status FROM shifts WHERE shift_id = OLD.shift_id) = 'CLOSED'
BEGIN
    SELECT RAISE(ABORT, 'ERR_SHIFT_CLOSED: Khong the cap nhat don hang thuoc ca da CLOSED.');
END;

CREATE TRIGGER trg_block_order_delete_closed_shift
BEFORE DELETE ON orders
FOR EACH ROW
WHEN (SELECT status FROM shifts WHERE shift_id = OLD.shift_id) = 'CLOSED'
BEGIN
    SELECT RAISE(ABORT, 'ERR_SHIFT_CLOSED: Khong the xoa don hang thuoc ca da CLOSED.');
END;
