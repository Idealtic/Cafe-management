# Cafe POS & Operations Management (MI3120 — HUST)

Bài tập lớn học phần **Phân tích Thiết kế Hệ thống (MI3120)** — Hệ thống Quản lý Bán hàng & Vận hành Quán Cafe tích hợp **Trợ lý AI Hỏi đáp dữ liệu (Read-only)**, vận hành nội bộ 100% offline trên mạng LAN và tự động chuyển chế độ **Offline Fallback** khi mất Internet.

## 1. Cấu trúc Repository
- `models/`: Đủ **27 cặp mô hình nguồn Draw.io** (`.drawio` XML không nén + `.png` 300 DPI) theo 6 thư mục `01_BFD_DFD/` → `06_Class_Patterns/` (tuân thủ [models/README.md](models/README.md)).
- `database/`: 3 script SQLite chuẩn 3NF (13 bảng, 4 Index, Trigger khóa ca `CLOSED`, giao dịch ACID `BEGIN IMMEDIATE`):
  - `database/schema.sql`
  - `database/seed_cafe.sql`
  - `database/transactions.sql`
- `demo/`: Web Demo MVP kiến trúc **Layered 5 tầng + Web Client–Server + MVC** (FastAPI + Jinja2 + SQLite3 + 4 Subsystems độc lập + 4 Design Patterns: Adapter, Factory, Observer, Dependency Injection).
- `docs/`: Tài liệu bài giảng gốc học phần (`docs/slide md/`) — chỉ đọc.

## 2. Hướng dẫn cài đặt & chạy Web Demo MVP (Offline từ DB trắng)

### Yêu cầu môi trường
- Python `3.11+`

### Các bước chạy nhanh
```bash
# 1. Tạo môi trường ảo & cài thư viện gọn
python -m venv .venv
# Windows (PowerShell):
.\.venv\Scripts\Activate.ps1
# Linux / macOS:
# source .venv/bin/activate

pip install -r demo/requirements.txt

# 2. Khởi chạy server (tự động khởi tạo demo/db/cafe_pos.db từ schema.sql & seed_cafe.sql)
uvicorn demo.main:app --reload
```
Mở trình duyệt tại: **http://127.0.0.1:8000**

*(Tùy chọn: để bật chế độ AI Online với Google Gemini, đặt biến môi trường `GEMINI_API_KEY`; nếu không cấu hình hoặc ngắt Internet, hệ thống tự động dùng `OfflineRuleEngineAdapter` trả số liệu thật từ SQLite chỉ đọc. Khi triển khai nhiều worker hoặc production, đặt `CAFE_SESSION_SECRET`, `VIETQR_HMAC_SECRET` và `CAFE_ALLOW_MOCK_VIETQR=0`.)*

## 3. Tài khoản Demo theo RBAC (PBKDF2-HMAC-SHA256 kèm salt riêng)
| Vai trò | Username | Mật khẩu Demo | Quyền & Màn hình chính |
|---|---|---|---|
| **Manager** | `manager01` | `CafeMgr@2026!` | Toàn quyền 6 màn hình (`SCR-01` → `SCR-06`), duyệt **Void** hóa đơn (`UC-08`), Menu/BOM/Kho (`UC-09`, `UC-10`), Báo cáo & Trợ lý AI Read-only (`UC-12`, `UC-14`) |
| **Cashier** | `cashier01` | `CafeCash01@2026` | Mở/đóng ca (`SCR-01`), POS & Sơ đồ bàn (`SCR-02`), Thanh toán Tiền mặt / VietQR (`SCR-04`), Tra cứu & đăng ký thành viên (`UC-13`) |
| **Cashier** | `cashier02` | `CafeCash02@2026` | Như `cashier01` |
| **Barista** | `barista01` | `CafeBar01@2026` | Quầy pha chế KDS Polling 3–4s (`SCR-03`: `PENDING → PREPARING → READY → SERVED`) & Báo tạm hết món (`UC-05`) |

## 4. Các kịch bản kiểm chứng chính
1. **Luồng E2E 5 bước:** Đăng nhập → Mở ca (`SCR-01`) → Lập đơn có Size & Topping (`SCR-02`) → Thanh toán Tiền mặt hoặc VietQR mock callback trừ kho ACID (`SCR-04`) → Pha chế KDS (`SCR-03`) → Xác nhận tồn kho giảm đúng BOM (`SCR-05`) → Xem Báo cáo & hỏi đáp AI Offline (`SCR-06`).
2. **Bảo toàn ACID (`NFR-05`):** Thanh toán đơn vượt quá tồn kho trả `409 INSUFFICIENT_STOCK` và `ROLLBACK` hoàn toàn (không trừ kho âm, không đẩy KDS).
3. **Khóa ca đã đóng (`UC-11`):** Trigger `trg_block_order_update_closed_shift` chặn sửa/xóa hóa đơn thuộc ca đã `CLOSED`.
4. **An toàn Read-only (`NFR-02`):** `ReadOnlyAnalyticsRepository` mở SQLite ở chế độ `mode=ro` + `PRAGMA query_only = ON`.
