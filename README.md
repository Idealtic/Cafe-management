# Cafe POS & Operations Management (MI3120 — HUST)

Bài tập lớn học phần **Phân tích Thiết kế Hệ thống (MI3120)** — Hệ thống Quản lý Bán hàng & Vận hành Quán Cafe tích hợp **Trợ lý AI Hỏi đáp dữ liệu (Read-only)**, vận hành nội bộ 100% offline trên mạng LAN và tự động chuyển chế độ **Offline Fallback** khi mất Internet.

## 1. Cấu trúc Repository
- `models/`: Đủ **27 cặp mô hình nguồn Draw.io** (`.drawio` XML không nén + `.png` 300 DPI) theo 6 thư mục `01_BFD_DFD/` → `06_Class_Patterns/` (tuân thủ [models/README.md](models/README.md)).
- `database/`: 3 script SQLite gồm 13 bảng nghiệp vụ, 2 bảng hỗ trợ (`order_requests`, `shift_close_counts`), 4 chỉ mục tra cứu, 1 chỉ mục duy nhất giới hạn một ca mở, trigger khóa ca `CLOSED` và giao dịch `BEGIN IMMEDIATE`.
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

Nếu đang giữ tệp SQLite từ bản cũ dùng SHA-256, tài khoản cũ cần đặt lại mật khẩu trước khi dùng. Máy chủ ghi cảnh báo khi phát hiện định dạng này. Để chạy với bộ tài khoản demo bên dưới và giữ nguyên dữ liệu cũ, chọn một đường dẫn **chưa có tệp** trước khi khởi động.

```powershell
$env:CAFE_DB_PATH = Join-Path $PWD "demo/db/cafe_demo_pr18.db"
uvicorn demo.main:app --reload
```


*(Tùy chọn: để bật chế độ AI Online với Google Gemini, đặt biến môi trường `GEMINI_API_KEY`; nếu không cấu hình hoặc ngắt Internet, hệ thống tự động dùng `OfflineRuleEngineAdapter` trả số liệu thật từ SQLite chỉ đọc. Khi triển khai nhiều worker hoặc production, đặt `CAFE_SESSION_SECRET`, `VIETQR_HMAC_SECRET` và `CAFE_ALLOW_MOCK_VIETQR=0`.)*

## 3. Tài khoản Demo theo RBAC (PBKDF2-HMAC-SHA256 kèm salt riêng)
| Vai trò | Username | Mật khẩu Demo | Quyền & Màn hình chính |
|---|---|---|---|
| **Manager** | `manager01` | `CafeMgr@2026!` | Toàn quyền 6 màn hình (`SCR-01` → `SCR-06`), duyệt **Void** hóa đơn (`UC-08`), Menu/BOM/Kho (`UC-09`, `UC-10`), Báo cáo & Trợ lý AI Read-only (`UC-12`, `UC-14`) |
| **Cashier** | `cashier01` | `CafeCash01@2026` | Mở/đóng ca (`SCR-01`), POS & Sơ đồ bàn (`SCR-02`), Thanh toán Tiền mặt / VietQR (`SCR-04`), Tra cứu & đăng ký thành viên (`UC-13`) |
| **Cashier** | `cashier02` | `CafeCash02@2026` | Như `cashier01` |
| **Barista** | `barista01` | `CafeBar01@2026` | Quầy pha chế KDS Polling 3–4s (`SCR-03`: `PENDING → PREPARING → READY → SERVED`) & Báo tạm hết món (`UC-05`) |

## 4. Các kịch bản kiểm chứng chính
1. **Luồng bán hàng** — Đăng nhập → Mở ca hoặc dùng ca mẫu đang mở (`SCR-01`) → Lập đơn có Size & Topping (`SCR-02`) → Thanh toán Tiền mặt hoặc VietQR mock callback trừ kho ACID (`SCR-04`) → Pha chế KDS (`SCR-03`) → Xác nhận tồn kho giảm đúng BOM (`SCR-05`) → Xem Báo cáo & hỏi đáp AI Offline (`SCR-06`).
2. **Bảo toàn ACID (`NFR-05`):** Thanh toán đơn vượt quá tồn kho trả `409 INSUFFICIENT_STOCK` và `ROLLBACK` hoàn toàn (không trừ kho âm, không đẩy KDS).
3. **Khóa ca đã đóng (`UC-11`):** Trigger `trg_block_order_update_closed_shift` chặn sửa/xóa hóa đơn thuộc ca đã `CLOSED`.
4. **An toàn Read-only (`NFR-02`):** `ReadOnlyAnalyticsRepository` mở SQLite ở chế độ `mode=ro` + `PRAGMA query_only = ON`.

## 5. Quy tắc vận hành và kiểm thử

- **Lưu đơn** — POS gửi `request_id` khi tạo đơn và dùng lại mã này nếu cần gửi lại cùng yêu cầu. API vẫn nhận yêu cầu tạo không có mã, khi đó không thể nhận diện lần gửi lại. Khi sửa món, gửi `version` của đơn đã tải. Nếu nhận `409 ORDER_VERSION_CONFLICT`, tải lại đơn để xem thay đổi của người khác.
- **Kho và thanh toán** — Từng món và topping phải có công thức đúng cỡ. Món đã báo tạm hết sẽ bị chặn cả khi thanh toán đơn nháp cũ. VietQR trong demo dùng callback mô phỏng. Mốc 5 giây áp dụng cho bước tạo QR. Trạng thái `PENDING` vẫn đang chờ xác nhận.
- **Đóng ca** — Hoàn tất hoặc hủy các đơn còn mở, nhập số tiền thực đếm và gửi đúng `shift_id`. Nếu lệch quỹ, thu ngân ghi giải trình, quản lý kiểm tra và duyệt đúng biên bản (`count_id`). Ca vẫn mở trong lúc chờ duyệt. Nếu quỹ lý thuyết thay đổi thì phải kiểm đếm lại.
- **Doanh thu** — Báo cáo và AI ghi nhận tiền theo ngày thu (`payments.paid_at`), trừ tiền vào ngày hoàn. Hệ thống dùng `orders.updated_at` làm thời điểm hoàn vì `VOIDED` là trạng thái cuối. Giá trị đơn trung bình tính trên các đơn đã thu trước khi trừ hoàn tiền.
- **Dữ liệu cũ** — Khi khởi động với DB đã có, ứng dụng bổ sung cột phiên bản, hai bảng hỗ trợ và chỉ mục giới hạn ca mở. Nếu DB có nhiều ca `OPEN`, cần đối soát trước khi nâng cấp. Quá trình này không đổi mật khẩu cũ. Chỉ chạy `schema.sql` trực tiếp trên DB có thể tạo lại vì script xóa các bảng cũ.

Từ thư mục gốc, chạy kiểm thử trên SQLite trong bộ nhớ hoặc tệp tạm bằng lệnh sau.

```bash
python -B -m unittest discover -s tests -v
```

Nếu có Node.js, chạy thêm `node --test tests/pos.test.cjs tests/payment.test.cjs` để kiểm tra thao tác lưu và đổi khách trên giao diện POS với DOM mô phỏng.


### Gọi API thanh toán

Lấy mã đơn và `version` tại `GET /api/orders/unpaid`. Gửi cả `order_id` và `version` khi gọi `POST /api/payments/quote` hoặc `POST /api/payments/checkout` cho tiền mặt và tạo QR. Khi nhận HTTP 409 `ORDER_VERSION_CONFLICT`, tải lại danh sách và xác nhận lại đơn cùng khách hàng trước khi báo giá hoặc thu tiền. Với `CASH`, trường `cash_received` phải là số tiền thực nhận. Thiếu trường này trả HTTP 422. Xác nhận VietQR mô phỏng vẫn dùng mã tham chiếu QR.
