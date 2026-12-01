# A4-ClassDiagram


## Slide 1

- Phân tích thiết kế hệ thống
- Biểu đồ lớp

## Slide 2

- Nội dung
- Khái niệm
- Các ký hiệu và ngữ nghĩa
- Thành lập biểu đồ
- Một số biểu đồ mẫu
- 2

## Slide 3

- Khái niệm
- Biểu đồ lớp là một loại biểu đồ tĩnh
- Mô tả cấu trúc của hệ thống dưới thành ngữ lớp và đối tượng
- Trong giai đoạn phân tích: mục đích chính là để tạo các thành ngữ sẽ được sử dụng thống nhất giữa người phân tích và người dùng
- Trong giai đoạn thiết kế: mục đích chính là tạo ra bộ khung mã cho lập trình viên
- 3

## Slide 4

- Lớp
- Lớp là khung để tạo các đối tượng với cùng chung thuộc tính và hành vi
- Thể hiện các dạng đồ vật, vị trí hay con người mà sẽ được thu thập và lưu trữ thông tin
- Các khái niệm trừu tượng mà xác định các thuộc tính và hành vi của tập các đối tượng
- 4

![Slide 4 - Hình 1](images/A4-ClassDiagram/slide_4_img_1.png)
![Slide 4 - Hình 2](images/A4-ClassDiagram/slide_4_img_2.jpg)

## Slide 5

- Đối tượng
- Thực thể đóng gói trạng thái và hành vi
- Mỗi đối tượng có 1 định danh duy nhất
  - Dùng để tham chiếu tới đối tượng
  - Để phân biệt đối tượng với các đối tượng khác
- 5
- Nguyên tổng thống mỹ Donald Trump

![Slide 5 - Hình 1](images/A4-ClassDiagram/slide_5_img_1.jpg)

## Slide 6

- Các dạng lớp
- Trong phân tích:
  - Con người, vị trí, sự kiện hay các sự vật mà hệ thống sẽ thu thập thông tin
  - Phát hiện qua nghiệp vụ của ứng dụng
- Trong thiết kế
  - Bổ sung thêm các đối tượng GUI như Form, Dialog, Command,…
- 6

## Slide 7

- Hai dạng lớp trong phân tích
- Lớp cụ thể:
  - Các lớp tìm thấy trong lĩnh vực nghiệp vụ ứng dụng
  - Thí dụ: lớp Customer, lớp Employee
- Lớp trừu tượng
  - Các khái niệm trừu tượng hữu dụng
  - Thí dụ: lớp Person
- 7

## Slide 8

- Thuộc tính của lớp
- Các tính chất của lớp mà hệ thống sẽ thu thập thông tin
- Thể hiện phần thông tin liên quan tới việc mô tả lớp trong lĩnh vực ứng dụng
- Thuộc tính gốc và thuộc tính dẫn xuất
- Thí dụ: Họ tên, điện thoại, mầu ưu thích…
- 8

![Slide 8 - Hình 1](images/A4-ClassDiagram/slide_8_img_1.jpg)

## Slide 9

- Hành vi của lớp
- Thể hiện các hoạt động hay chức năng mà lớp sẽ thực hiện
- Mô tả các hoạt động mà các đối tượng của lớp có khả năng đáp ứng
- Có thể được nhóm vào các nhóm như nhóm hành vi thiết lập, nhóm truy vấn hay nhóm cập nhật thông tin
- 9

## Slide 10

- Các ký hiệu
- Lớp
- Thuộc tính
- Phương thức
- 10

![Slide 10 - Hình 1](images/A4-ClassDiagram/slide_10_img_1.png)

## Slide 11

- Các ký hiệu
- 11
- methods
- class name
- Video
- +rentMovie()
- Customer
- -CID:  int
- -name:  String
- +authenticateCustomer ()
- relationship
- rents
- 1..*
- 1..*
- multiplicity
- visibility
- attributes
- -cassetteID : int
- -cassetteVolumeNo:  int

## Slide 12

- Thuộc tính truy cập
- +: public
- -: private
- #: protected
- ~: package
- 12
- Áp dụng cho cả thuộc tính và hành vi

![Slide 12 - Hình 1](images/A4-ClassDiagram/slide_12_img_1.png)

## Slide 13

- Quan hệ
- Thể hiện kết nối giữa các lớp
- 13

![Slide 13 - Hình 1](images/A4-ClassDiagram/slide_13_img_1.png)

## Slide 14

- Quan hệ phụ thuộc
- Phụ thuộc qua:
  - Biến toàn cục
  - Biến cục bộ
  - Tham số
- 14

![Slide 14 - Hình 1](images/A4-ClassDiagram/slide_14_img_1.png)

## Slide 15

- Quan hệ liên kết
- 15

![Slide 15 - Hình 1](images/A4-ClassDiagram/slide_15_img_1.png)
![Slide 15 - Hình 2](images/A4-ClassDiagram/slide_15_img_2.png)
![Slide 15 - Hình 3](images/A4-ClassDiagram/slide_15_img_3.png)

## Slide 16

- Quan hệ thừa kế
- 16
- Quan hệ hiện thực hóa

![Slide 16 - Hình 1](images/A4-ClassDiagram/slide_16_img_1.png)
![Slide 16 - Hình 2](images/A4-ClassDiagram/slide_16_img_2.png)

## Slide 17

- Thí dụ
- ATM
- 17

![Slide 17 - Hình 1](images/A4-ClassDiagram/slide_17_img_1.png)

## Slide 18

- Thí dụ
- Quản lý khách sạn
- 18

![Slide 18 - Hình 1](images/A4-ClassDiagram/slide_18_img_1.png)

## Slide 19

- 19

![Slide 19 - Hình 1](images/A4-ClassDiagram/slide_19_img_1.png)

## Slide 20

- 20

![Slide 20 - Hình 1](images/A4-ClassDiagram/slide_20_img_1.png)