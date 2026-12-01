# Lesson3-SA


## Slide 1

- Phân tích thiết kế hệ thống
- Phân tích hệ thống

## Slide 2

- Nội dung
- Khái niệm phân tích hệ thống
- Phân tích theo phương pháp có cấu trúc
- Một số mô hình và phương tiện diễn tả chức năng
- Phương pháp phân tích có cấu trúc
- 2

## Slide 3

- Phân tích hệ thống
- Phân tích là “mổ xẻ” vấn đề để hiểu, để chuẩn hóa và để tìm ra lời giải cho vấn đề.
- Đầu vào: đặc tả yêu cầu phần mềm
- Đầu ra: mô tả hệ thống “làm gì” và lời giải lôgíc cho vấn đề.
- Phân tích nhằm diễn tả hệ thống ở mức lôgíc
- 3

## Slide 4

- Phân tích hệ thống
  - Diễn tả vật lý và diễn tả lôgic
- Diễn tả HT cũ làm như thế nào?
- Diễn tả HT cũ làm gì?
- Diễn tả HT mới làm gì?
- Diễn tả HT mới làm như thế nào?
- (1)
- (2)
- (3)
- Mức vật lý
- Mức Lôgic
- 4

## Slide 5

- Phân tích theo phương pháp có cấu trúc
- Tư tưởng “có cấu trúc” là tư tưởng “chia để trị”
- Tư tưởng top-down.
- Luôn đặt câu hỏi “làm gì” và để làm việc đó thì phải “làm gì” khác
- Hướng vào chức năng, dữ liệu của hệ thống
- 5

## Slide 6

- Biểu đồ phân cấp chức năng
  - Là biểu đồ diễn tả sự phân rã dần dần các chức năng từ đại thể đến chi tiết
- QL Bán hàng
- QL hàng hóa
- QL hóa đơn
- QL khách hàng
- QL nhà cung cấp
- Quản lý hóa đơn bán
- Quản lý hóa đơn nhập
- 6
- Một số mô hình và phương tiện diễn tả chức năng

## Slide 7

- Đặc điểm của biểu đồ phân cấp chức năng là:
  - Cho một cách nhìn khái quát, dễ hiểu, từ đại thể đến chi tiết về các chức năng, nhiệm vụ cần thực hiện.
  - Rất dễ thành lập, bằng cách phân rã dần dần các chức năng từ trên xuống.
  - Có tính chất tĩnh, bởi chúng chỉ cho thấy các chức năng mà không cho thấy trình tự xử lý.
  - Thiếu vắng sự trao đổi thông tin giữa các chức năng.
- 7

## Slide 8

- Biểu đồ luồng dữ liệu
- Là loại biểu đồ nhằm mục đích diễn tả một quá trình xử lý thông tin với các yêu cầu sau:
  - Sự diễn tả là ở mức lôgic
  - Chỉ rõ các chức năng (con) phải thực hiện để hoàn tất quá trình xử lý cần mô tả
  - Chỉ rõ các thông tin được chuyển giao giữa các chức năng đó và qua đó phần nào thấy được trình tự thực hiện của chúng
- 8

## Slide 9

- 5 yếu tố biểu diễn
- Các chức năng
- Định nghĩa: chức năng là một quá trình biến đổi dữ liệu
- Biểu diễn: hình tròn hoặc hình ôvan
- Tên chức năng phải là một động từ (có thêm bổ ngữ nếu cần)
- Tên chức năng
- Tên chức năng
- Lập hóa đơn
- 9
- Lưu ý: Cần vẽ chính xác các ký hiệu

## Slide 10

- Các luồng dữ liệu
- Định nghĩa: luồng dữ liệu là một tuyến truyền dẫn thông tin vào hay ra một chức năng nào đó
- Biểu diễn: mũi tên với tên luồng viết bên trên
- Tên luồng dữ liệu phải là một danh từ
- Tên luồng dữ liệu
- Hóa đơn
- Các kho dữ liệu
- Định nghĩa: kho dữ liệu là một dữ liệu (đơn hay có cấu trúc) được lưu lại, để có thể được truy nhập nhiều lần về sau
- Biểu diễn: hai đoạn thẳng nằm ngang, kẹp giữa tên của kho dữ liệu
- Tên kho dữ liệu phải là một danh từ
- Tên kho dữ liệu
- Hóa đơn
- 10

## Slide 11

- Chỉ đọc
- Chỉ viết
- Đọc và viết
- Kiểm tra hồ sơ
- Truy nhập toàn bộ dữ liệu
- Địa chỉ
- thí sinh
- Hồ sơ thí sinh
- Làm giấy báo thi
- Truy nhập một phần dữ liệu
- Hồ sơ thí sinh
- 11

## Slide 12

- Các đối tác
- Định nghĩa: đối tác (tác nhân ngoài) là một thực thể ngoài hệ thống, có trao đổi thông tin với hệ thống
- Biểu diễn: hình chữ nhật bên trong có tên đối tác
- Tên đối tác phải là một danh từ
- Tên đối tác
- Khách hàng
- Các tác nhân trong
- Định nghĩa: tác nhân trong là một chức năng hay một hệ con của hệ thống, được mô tả ở một trang khác của mô hình, nhưng có trao đổi thông tin với các phần tử thuộc trang hiện tại của mô hình
- Biểu diễn: hình chữ nhật thiếu cạnh trên, trong đó viết tên tác nhân trong
- Tên tác nhân trong phải là một động từ
- Tên tác nhân trong
- Quản lý kho hàng
- 12

## Slide 13

- Các phương tiện đặc tả chức năng
- Đặc tả chức năng
  - Phần đầu:
    - Tên chức năng
    - Các dữ liệu vào
    - Các dữ liệu ra
  - Phần thân: mô tả nội dung xử lý, thường sử dụng
    - Các phương trình toán học
    - Các bảng quyết định, cây quyết định
    - Các sơ đồ khối
    - Các ngôn ngữ tự nhiên cấu trúc hóa
- 13

## Slide 14

- Phương pháp phân tích có cấu trúc (SA)
- Kỹ thuật phân mức
  - Phân rã dần dần từ trên xuống
  - Áp dụng cho biểu đồ phân rã chức năng (BPC) và biểu đồ luồng dữ liệu (BLD)
  - BPC:
- Quản lý bán hàng
- Hỗ trợ ra quyết định
- Quản lý hóa đơn
- Quản lý tài chính
- …
- Lập hóa đơn
- Tìm kiếm hóa đơn
- 14

## Slide 15

  - BLD:
    - Mức 0, còn gọi là mức bối cảnh hay khung cảnh: chỉ gồm 1 BLD trong đó chỉ có 1 chức năng duy nhất trao đổi các thông tin với các đối tác
    - Mức 1, còn gọi là mức đỉnh, cũng chỉ gồm 1 BLD.
    - Mức 2, 3, 4, … mỗi mức gồm nhiều BLD thể hiện sự phân rã của chức năng mức trên.
  - Một số quy tắc:
    - Bảo toàn luồng dữ liệu từ mức trên xuống các mức dưới
    - Bảo toàn đối tác
    - Kho dữ liệu không xuất hiện trong BLD khung cảnh
- 15

## Slide 16

- Kỹ thuật chuyển BLD vật lý thành BLD lôgic
  - Ba loại yếu tố vật lý có thể lẫn vào các BLD
  - Các yếu tố vật lý xuất hiện tường minh trong ngôn từ hay hình vẽ
  - Các chức năng vật lý
  - Các cấu trúc vật lý
- BLD vật lý
- mức đỉnh
- Triển khai xuống thấp
- để làm lộ các chức năng vật lý
- Xóa các chức năng
- vật lý
- Nối lại các luồng dữ liệu
- Gom nhóm các chức năng
- để tổ chức lại các BLD
- BLD lôgic
- mức đỉnh
- 16

## Slide 17

- Kỹ thuật chuyển BLD của HT cũ sang BLD của HT mới
  - Khoanh các vùng cần thay đổi
  - Xóa phần BLD bên trong vùng nhưng vẫn giữ lại các luồng dữ liệu vào/ra
  - Xác định lại chức năng tổng quát mới của vùng thay đổi.
- 17