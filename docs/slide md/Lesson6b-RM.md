# Lesson6b-RM


## Slide 1

- Phân tích thiết kế hệ thống
- Thiết kế hệ thống về dữ liệu
- - mô hình dữ liệu quan hệ

## Slide 2

- Nội dung
- Chuyển từ mô hình E/A sang mô hình quan hệ để thực hiện việc chuẩn hóa
- Bổ sung các ràng buộc toàn vẹn
- Thiết kế các phi chuẩn
- Thiết kế các chỉ mục
- Thiết kế các thủ tục lưu sẵn, trigger
- 2

## Slide 3

- Mô hình quan hệ
- Ưu điểm:
  - Đơn giản: biểu diễn dưới 1 dạng duy nhất là quan hệ
  - Chặt chẽ: Các khái niệm được hình thức hóa cao, cho phép áp dụng các công cụ toán học
  - Trừu tượng hóa cao: ở mức quan niệm, độc lập với mức vật lý
  - Cung cấp các ngôn ngữ truy cập mức cao
- 3

## Slide 4

- Quan hệ, thuộc tính, lược đồ quan hệ
- 4

## Slide 5

- Chiếu, chọn, kết nối
- 5

## Slide 6

- Phụ thuộc hàm
- 6

## Slide 7

- Tiên đề Armstrong
- 7

## Slide 8

- Một số dạng chuẩn
- Chuẩn 1 (1NF): miền thuộc tính là các miền đơn
- Chuẩn 2 (2NF): là 1NF và phụ thuộc hàm sơ đẳng vào khóa
- Chuẩn 3 (3NF): là 2NF và phụ thuộc hàm trực tiếp vào khóa
- Dị thường dữ liệu:
  - Khi cập nhật
  - Khi xóa bỏ
  - Khi bổ sung
- 8

## Slide 9

- Các ràng buộc toàn vẹn
- Ràng buộc toàn vẹn (integrity constraint) là một đặc tả mà một cơ sở dữ liệu phải thỏa mãn để giữ được tính đúng đắn của nó.
- Các ràng buộc toàn vẹn gắn với một mô hình quan hệ thường chia thành 2 loại: các ràng buộc toàn vẹn tĩnh và các ràng buộc toàn vẹn động
- 9

## Slide 10

- Các ràng buộc toàn vẹn tĩnh
- Ràng buộc trên thuộc tính
  - Tồn tại
  - Miền giá trị
  - Giá trị mặc định
- Các ràng buộc trên bộ
- Các ràng buộc trên quan hệ
  - Khóa
  - Phụ thuộc hàm
  - Dạng chuẩn
  - Bản số
- Các ràng buộc trên nhiều quan hệ
  - Ràng buộc về khóa ngoại
  - Ràng buộc toàn vẹn tham chiếu
- 10
- Các điều kiện mà CSDL phải thỏa mãn vào bất kỳ thời điểm nào

![Slide 10 - Hình 1](images/Lesson6b-RM/slide_10_img_1.jpg)

## Slide 11

- Các ràng buộc toàn vẹn động
- Là các đặc tả một thay đổi trạng thái đúng đắn của CSDL
- Các ràng buộc định nghĩa bởi các tiên đề, hậu đề
  - Ràng buộc loại tiền đề
  - Ràng buộc loại hậu đề
  - Ràng buộc tiền và hậu đề
- Các ràng buộc định nghĩa bởi luật ứng xử (chỉ ra các hành động phải thực hiện khi có một thay đổi nào đó trong CSDL)
- 11

## Slide 12

- Biểu diễn các ràng buộc
- Dạng bảng

| TT | Tên trường | Diễn giải | PK | FK | NULL | Default | Ghi chú |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 1 | MaSV | Mã sinh viên | X |  |  |  |  |
| 2 | TenSV | Tên sinh viên |  |  |  |  |  |
| 3 | NgaySinh | Ngày sinh |  |  |  |  |  |
| 4 | DiaChi | Địa chỉ |  |  |  |  |  |
| 5 | DienThoai | Điện thoại |  |  |  |  |  |
| 6 | Active | 1; nếu dừng học; 0 nếu đang học |  |  |  |  |  |
| 7 | GhiChu | Ghi chú |  |  |  |  |  |

- 12

## Slide 13

- Thiết kế các phi chuẩn
- Thiết kế là sự thỏa hiệp giữa logic thuần và điều kiện vật lý
- Thí dụ thỏa hiệp giữa tối ưu hóa kích thước dữ liệu lưu trữ và tốc độ xử lý
- Nguyên tắc đảm bảo tính sẵn sàng: dư thừa => phi chuẩn
- 13

## Slide 14

- Thiết kế các chỉ mục
- Chỉ mục giúp tăng tốc độ tìm kiếm
- Hiểu biết về chỉ mục và các truy vấn giúp thiết kế các chỉ mục tốt
- Nguyên tắc: tìm kiếm trên thuộc tính gì thì lập chỉ mục trên thuộc tính đó
- 14

## Slide 15

- Thiết kế các thủ tục lưu sẵn, trigger
- Nguyên tắc: chức năng của hệ thống càng được đặt sâu (các tầng thấp) càng tốt
- Thủ tục (ràng buộc/logic nghiệp vụ) được đặt càng gần dữ liệu càng tốt
- 15

## Slide 16

- Thí dụ mô hình dữ liệu
- 16
- (Có trong thi cuối kỳ: thiết kế csdl)
- Chuẩn hoá CSDL
- Xác định kiểu dữ liệu
- Xác định ràng buộc: PK, FK,…

![Slide 16 - Hình 1](images/Lesson6b-RM/slide_16_img_1.png)