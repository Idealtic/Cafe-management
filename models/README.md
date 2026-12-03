# QUY CHUẨN VẼ MÔ HÌNH DRAW.IO (`models/`)

Quy chuẩn bắt buộc cho cả **4 thành viên** và **AI Agent** khi tạo file `.drawio`, xuất ảnh `.png` và review Pull Request trong `models/`.

---

## 1. Quy tắc file & Đồng bộ
- **Công cụ**: Draw.io (`app.diagrams.net`), lưu dạng `.drawio` (XML không nén, `compressed="false"`).
- **Quy tắc cặp file**: Mỗi mô hình gồm 2 file cùng tên trong đúng thư mục `models/01–06/`:
  - `<ten_file>.drawio`
  - `<ten_file>.png`
- **Cấm đẩy lên GitHub**: `*.drawio.bkp`, ảnh nháp, tên file ngoài danh mục Mục 6.
- **Đồng bộ Overleaf**: Sau khi PR được merge vào `main`, người vẽ upload bản `.png` lên `figures/` trên Overleaf, giữ nguyên tên file.

---

## 2. Font, Cỡ chữ & Bố cục (Chốt cứng 1 chuẩn)

| Thuộc tính | Giá trị bắt buộc |
|---|---|
| **Font chữ** | `Arial` |
| **Tiêu đề khung / Package / Swimlane** | `13pt` Bold |
| **Tên khối chính** *(Class, Table, Entity, Process, Use Case, Subsystem, Participant)* | `12pt` Bold |
| **Thuộc tính, phương thức, nhãn mũi tên, stereotype, chú thích** | `11pt` Regular *(không dùng nhỏ hơn `11pt`)* |
| **Grid & Snap** | `grid="1"`, `gridSize="10"` *(tọa độ và kích thước khối chia hết cho `10`)* |
| **Khoảng cách giữa các khối** | Tối thiểu `40px` |
| **Chiều rộng tối đa sơ đồ** | `1200px` |
| **Hướng bố cục** | **Trên → Dưới**: BPC (`01`), Activity (`03`), Kiến trúc tầng (`04`).<br>**Trái → Phải**: DFD (`01`), Use Case (`03`: Actor chính trái – Boundary giữa – Actor phụ phải), BCE (`03`), ERD & 3NF (`02`).<br>**2 trục**: Sequence (`05`: Trái → Phải theo vai trò + Trên → Dưới theo thời gian).<br>**Dưới → Trên** cho cây kế thừa/hiện thực hóa và **Trái → Phải** cho liên kết ngang: Class & Patterns (`06`). |
| **Kiểu đường nối (`strokeWidth=1.5`)** | **Đường thẳng (`edgeStyle=none`)**: Use Case (`03`) và message ngang trong Sequence (`05`).<br>**Vuông góc (`edgeStyle=orthogonalEdgeStyle;jumpStyle=arc;`)**: BPC/DFD (`01`), ERD/3NF (`02`), Activity/BCE (`03`), Architecture (`04`), Self-call chữ U (`05`), Statechart (`05`), Class/Patterns (`06`). |

---

## 3. Bảng màu chuẩn (Chốt cứng mã Hex)

| Thành phần | `fillColor` | `strokeColor` | `fontColor` |
|---|---|---|---|
| **Nền Canvas khi xuất** | `#FFFFFF` | — | `#0F172A` |
| **Khối mặc định** *(Entity, Class, Table, Use Case, Process, State)* | `#FFFFFF` | `#334155` | `#0F172A` |
| **Khung nhóm** *(System Boundary, Swimlane, Package, Node)* | `#F8FAFC` | `#475569` | `#0F172A` |
| **Header khung nhóm / Header bảng CSDL** | `#E2E8F0` | `#334155` | `#0F172A` |
| **Boundary / UI / External Actor** | `#F1F5F9` | `#475569` | `#0F172A` |
| **Control / Service / Interface / Subsystem Proxy** | `#EFF6FF` | `#1D4ED8` | `#0F172A` |
| **Luồng lỗi / `ROLLBACK` / Alternate cảnh báo** | `#FEF2F2` | `#B91C1C` | `#7F1D1D` |
| **Đường nối & Nhãn đường nối** | `#FFFFFF` *(nền chữ)* | `#1E293B` | `#0F172A` |

---

## 4. Quy chuẩn Ký hiệu khớp Slide Bài giảng

1. **`01_BFD_DFD/` (`Lesson3-SA` — Yourdon/DeMarco)**:
   - **BPC**: Cây 3 mức từ trên xuống, tên dùng **cụm động từ**, đánh số `1`, `1.1`, `1.1.1`.
   - **DFD**:
     - **Đối tác / External Entity**: Hình chữ nhật, tên là **danh từ**.
     - **Chức năng / Process**: **Hình elip (`ellipse`)**, tên là **cụm động từ** kèm mã số (`1.0`, `1.1`...).
     - **Kho dữ liệu / Data Store**: **Hai đoạn thẳng song song nằm ngang** hở 2 đầu trái–phải (`shape=partialRectangle;top=1;bottom=1;left=0;right=0;`), kẹp tên là **danh từ** kèm mã `D1 ...`.
     - **Luồng dữ liệu / Data Flow**: Mũi tên kèm nhãn **cụm danh từ** đặt bên trên mũi tên; phân biệt đúng chiều đọc/ghi vào kho.
     - **Tác nhân trong**: Hình chữ nhật **thiếu cạnh trên** (`top=0;left=1;right=1;bottom=1;`), tên là **động từ**.
   - **Phân mức & 3 quy tắc cân bằng**:
     - `dfd_context`: *DFD Ngữ cảnh (Mức 0 bối cảnh)* — 1 chức năng tổng thể + các đối tác, **không có kho dữ liệu**.
     - `dfd_level0`: *DFD Mức 0 theo đề bài (Mức 1 đỉnh theo Lesson3-SA)*.
     - `dfd_detail_*`: *DFD Mức chi tiết (Mức 2 theo Lesson3-SA)*.
     - Bắt buộc **bảo toàn 100% luồng dữ liệu** và **bảo toàn đối tác** giữa mức cha và mức con.

2. **`02_ERD_Schema/` (`Lesson4-EA`, `Lesson6b-RM`, `Lesson14`)**:
   - **ERD (`erd_extended`, `erd_restricted`)**: Thực thể = hình chữ nhật, Liên kết = hình thoi kèm nhãn động từ (bản `erd_extended` thêm thuộc tính elip), bản số ghi `1`, `*`, `0..*`. Dùng **liên kết đệ quy** cho `Topping` (không dùng thuật ngữ `FK đệ quy` trong ERD). Ở `erd_restricted`, thực thể hóa 3 liên kết `N–N` thành thực thể mới kèm liên kết `1–*` để thành **13 thực thể/bảng** (`0` thuộc tính đa trị).
   - **Lược đồ quan hệ (`relational_schema_3nf`)**: Hộp bảng 2 phần (header `#E2E8F0`, thân `#FFFFFF`), đường nối **Crow's Foot**, **gạch chân** `PK`, ghi `(FK)` sau khóa ngoại, ghi rõ `UNIQUE`, `NOT NULL`, `CHECK` và ghi chú `ON DELETE CASCADE` cho FK từ quan hệ Composition.

3. **`03_UseCase_Activity_BCE/` (`A1`, `A3`, `Lesson7`, `Lesson9`)**:
   - **Use Case (`uc_diagram_overview`)**: Đủ **5 Actors** (Stickman; hệ thống ngoài gắn thêm `<<actor>>`), **14 UC** (Oval) nằm trong System Boundary chữ nhật; *Đăng nhập* là Precondition (không vẽ thành UC). Đường nối **thẳng**: Association = nét liền không mũi tên; `<<include>>` = nét đứt mũi tên mở `Base → Included`; `<<extend>>` = nét đứt mũi tên mở `Extension → Base`.
   - **Activity (`act01..act03`)**: Dùng **Swimlanes** theo vai trò; `1` Initial (tròn đặc), Action (chữ nhật bo góc), Decision & Merge (hình thoi `◇`, nhánh ra có `[guard]`), Fork & Join (thanh đậm đồng bộ song song), Final (bullseye `◉`).
   - **BCE (`bce_uc06_payment`)**: Hộp lớp kèm stereotype `<<boundary>>`, `<<control>>`, `<<entity>>` cho `UC-06`. Bắt buộc tuân thủ luật giao tiếp `Actor ↔ <<boundary>> ↔ <<control>> ↔ <<entity>>` (cấm nối tắt).

4. **`04_Architecture_Subsys/` (`Lesson5-AM`, `Lesson8`, `Lesson10–12`)**:
   - Đúng kiến trúc **5 tầng + Client–Server + MVC**; phụ thuộc 1 chiều từ tầng trên xuống tầng dưới, **cấm phụ thuộc vòng và vượt tầng**.
   - 4 Subsystems (`PaymentSubsystem`, `InventorySubsystem`, `NotificationSubsystem`, `AIAssistantSubsystem`) nối Realization (`..▷`) tới hộp `<<interface>>` tên `I...`, kèm `<<subsystem proxy>>`. **Interface không phát message ngược ra ngoài** (`Lesson11` Slide 8).

5. **`05_Sequence_State/` (`A2`, `Lesson11`, `Lesson13`)**:
   - **Sequence (`sd01..sd04`)**: Lifeline dạng `:ClassName` (đường thẳng đứng nét đứt, actor dùng `<<actor>>`), bắt buộc có **Activation bar** trên lifeline. Đường nối ngang:
     - **Synchronous**: nét liền, mũi tên đặc (`dashed=0;endArrow=block;endFill=1`).
     - **Asynchronous**: nét liền, mũi tên mở (`dashed=0;endArrow=open;endFill=0`).
     - **Return**: nét đứt, mũi tên mở (`dashed=1;endArrow=open;endFill=0`).
     - **Self-call**: đường vòng chữ U sang phải quay lại cùng Activation bar (`edgeStyle=orthogonalEdgeStyle`).
     - Dùng combined fragments `alt` / `opt` / `loop` kèm `[guard]`; `sd04_payment_acid_tx` thể hiện rõ `BEGIN IMMEDIATE` / `COMMIT` / `ROLLBACK`.
   - **Statechart (`statechart_order`)**: `1` Initial → States (chữ nhật bo góc) → Final (bullseye); nhãn chuyển trạng thái `event [guard] / action`.

6. **`06_Class_Patterns/` (`A4`, `Lesson13`, `Lesson15a–c`)**:
   - **`class_diagram_design`**: Lớp đủ 3 ngăn (`ClassName`, `attributes`, `operations()`), visibility (`+`, `-`, `#`), suy dẫn `/`, **gạch chân** thành phần `static`, **in nghiêng** tên lớp/phương thức `abstract`. Dùng đúng mũi tên chuẩn `A4`: Association (`—` một/hai chiều `—>`), Aggregation (`◇—`), Composition (`◆—`), Dependency (`..>`), Generalization (`—▷`), Realization (`..▷`); bao quát đủ lớp miền khớp 13 bảng CSDL và lớp thiết kế.
   - **`pattern_*`**: Lấy cấu trúc lớp từ `Lesson15a–c` nhưng bắt buộc dùng đúng mũi tên chuẩn UML của `A4` (`..▷`, `—▷`, `..>`).

---

## 5. Cách xuất PNG 300 DPI (Bắt buộc)

Trong Draw.io chọn **`File` → `Export as` → `PNG...`** với cấu hình cố định:
- **Zoom**: `300%`
- **Border Width**: `15`
- **Transparent Background**: **Tắt** *(bỏ tick)*
- **Grid**: **Tắt** *(bỏ tick)*
- **Include a copy of my diagram**: **Tắt** *(bỏ tick)*

---

## 6. Danh mục 27 file chuẩn

| Thư mục `models/` | Chủ kiểm tra thư mục | Tên file chuẩn (`<ten>.drawio` + `<ten>.png`) | Chủ vẽ | Số cặp |
|---|---|---|---|---:|
| `01_BFD_DFD/` | **Phú** | `bpc_functional_hierarchy`, `dfd_context`, `dfd_level0`, `dfd_detail_1_sales`, `dfd_detail_3_inventory` | Phú (5) | **5** |
| `02_ERD_Schema/` | **Sơn** | `erd_extended`, `erd_restricted`, `relational_schema_3nf` | Sơn (3) | **3** |
| `03_UseCase_Activity_BCE/` | **Chi** | `uc_diagram_overview` *(Chi)*, `act01_pos_barista` *(Chi)*, `act02_payment_flow` *(Hoàng)*, `act03_shift_reconciliation` *(Sơn)*, `bce_uc06_payment` *(Hoàng)* | Chi (2), Hoàng (2), Sơn (1) | **5** |
| `04_Architecture_Subsys/` | **Hoàng** | `arch_5tier_mvc` *(Hoàng)*, `deployment_client_server` *(Hoàng)*, `subsystems_overview_payment_ai` *(Hoàng)*, `subsys_notification` *(Chi)*, `subsys_inventory` *(Phú)* | Hoàng (3), Chi (1), Phú (1) | **5** |
| `05_Sequence_State/` | **Chi** | `sd01_pos_create_order_kds` *(Chi)*, `statechart_order` *(Chi)*, `sd02_payment_gateway_adapter` *(Hoàng)*, `sd03_inventory_deduct_bom` *(Phú)*, `sd04_payment_acid_tx` *(Sơn)* | Chi (2), Hoàng (1), Phú (1), Sơn (1) | **5** |
| `06_Class_Patterns/` | **Phú** | `class_diagram_design` *(Phú)*, `pattern_di` *(Phú)*, `pattern_adapter_factory` *(Hoàng)*, `pattern_observer` *(Chi)* | Phú (2), Hoàng (1), Chi (1) | **4** |
| **Tổng** | | | **Hoàng: 7 \| Chi: 6 \| Phú: 9 \| Sơn: 5** | **27** |

---

## 7. Checklist cho AI Agent & Reviewer trước khi mở PR

1. XML có `compressed="false"`, `grid="1"`, `gridSize="10"`, `math="0"`, `background="#FFFFFF"`.
2. Toàn bộ `style` dùng `html=1;whiteSpace=wrap;fontFamily=Arial;` và `fontSize` chỉ nhận 3 mức `11`, `12`, `13`.
3. Đường nối đúng loại: `edgeStyle=none` cho Use Case và message ngang Sequence; `edgeStyle=orthogonalEdgeStyle;jumpStyle=arc;` cho các sơ đồ còn lại và self-call chữ U, kèm `strokeColor=#1E293B;strokeWidth=1.5;labelBackgroundColor=#FFFFFF;`.
4. Kiểm tra trực tiếp file `.png`: nền trắng, chữ đọc rõ, không đè chữ lên dây nối, không cắt viền khối.
5. Khớp 100% ký hiệu slide (Mục 4) và tên 5 Actors, 14 UC, 13 bảng, 4 Subsystems, Interface `I...`.
6. Đủ cặp `.drawio` + `.png` đúng tên trong bảng Mục 6, không có file `.bkp` hay file dư thừa.
