# Lesson5-AM


## Slide 1

- Phân tích thiết kế hệ thống
- Phân tích hệ thống về kiến trúc

## Slide 2

- Nội dung
- Phân tích kiến trúc hệ thống
- Kiến trúc vật lý hệ thống
- Kiến trúc phần mềm hệ thống
- 2

## Slide 3

- Phân tích kiến trúc hệ thống
- Phân tích kiến trúc hệ thống là “mổ xẻ” vấn đề để hiểu, để chuẩn hóa và để tìm ra cấu trúc khối của hệ thống bao gồm các khối vật lý và khối phần mềm.
- Đầu vào: đặc tả yêu cầu phần mềm
- Đầu ra: mô tả các khối phần cứng và phần mềm.
- Phân tích nhằm diễn tả hệ thống ở mức lôgíc
- 3

## Slide 4

- Kiến trúc phần cứng
- Máy độc lập
- Mạng cục bộ
- Mạng intranet/internet
- Cloud/private cloud/hybrid cloud
- 4

## Slide 5

- Kiến trúc vật lý hệ thống
- Kiến trúc độc lập
  - Ứng dụng Desktop/Mobile
  - Database/file base
- 5
- Cài trên máy độc lập, vd game offline

![Slide 5 - Hình 1](images/Lesson5-AM/slide_5_img_1.jpg)
![Slide 5 - Hình 2](images/Lesson5-AM/slide_5_img_2.jpg)
![Slide 5 - Hình 3](images/Lesson5-AM/slide_5_img_3.jpg)
![Slide 5 - Hình 4](images/Lesson5-AM/slide_5_img_4.png)
![Slide 5 - Hình 5](images/Lesson5-AM/slide_5_img_5.jpg)
![Slide 5 - Hình 6](images/Lesson5-AM/slide_5_img_6.png)

## Slide 6

- Kiến trúc vật lý hệ thống
- Kiến trúc mạng
  - Database tập trung/phân tán
  - Thin Client (lấy dữ liệu từ bên khác)/Thick Client (xử lý chủ yếu ở local)
- 6

![Slide 6 - Hình 1](images/Lesson5-AM/slide_6_img_1.png)
![Slide 6 - Hình 2](images/Lesson5-AM/slide_6_img_2.png)

## Slide 7

- Các mô hình triển khai trên cloud
- Iaas (Infrastructure as a service): Cung cấp máy ảo, lưu trữ, mạng (VD AWS, EC2, GCP Computer Engine)
- Paas (Platform as a service): Cung cấp nền tảng triển khai ứng dụng (VD App Engine, Elastic Beanstalk)
- Saas (Software as a service): Cung cấp ứng dụng hoàn chỉnh trên cloud (VD Gmail, Salesforce)
- Faas (Function as a service): Chạy hàm không máy chủ (VD AWS Lambda, Cloud Function)
- 7
- Tận dụng các dịch vụ của đám mây để đạt được:
- Khả năng mở rộng (sacalability)
- Linh hoạt (flexibility)
- Độ sẵn sàng cao (high availability
- Bảo mật (security)
- Tối ưu chi phí (cost efficiency

## Slide 8

- Kiến trúc phần mềm
- Là cấu trúc cơ bản của một hệ thống phần mềm và quy tắc của việc tạo ra những cấu trúc và hệ thống như vậy
- Mỗi cấu trúc gồm:
  - Sự sắp xếp của các phần tử phần mềm
  - Mối quan hệ giữa các phần tử
  - Tính chất của các phần tử đó
- 8

## Slide 9

- Tại sao kiến trúc phần mềm quan trọng
- Cung cấp khung làm việc rõ ràng
- Đảm bảo hiệu suất và khả năng mở rộng
- Tối ưu hoá ngân sách và tài nguyên
- Dễ dàng bảo trì và cập nhật
- Giảm thiểu rủi ro
- Tăng cường bảo mật
- Hỗ trợ quyết định kỹ thuật
- Tăng khả năng hợp tác
- 9

## Slide 10

- Mẫu phân tầng
- 2-tier: Client <-> database. VD ứng dụng desktop kết nối trực tiếp DB
- 3-tier: Presentation <-> Business Logic <-> Data. Dạng kinh điển nhất
- N-tier: UI <-> API <-> Service <-> Domain <-> Data access <-> Database. Phù hợp hệ thống lớn hơn
- Layered + MVC: Trong tầng Presentation dùng Model-View-controller để tách giao diện, điều khiển và dữ liệu hiển thị
- Layered + Service/Repository: Controller -> Service -> Repository -> Database
- 10

## Slide 11

- Mẫu phân tầng
- MVC – Model View Controller
  - Model: dữ liệu và nghiệp vụ
  - View: giao diện người dung
  - Controller: nhận yêu cầu, điều phối Model và View
  - Luồng điển hình: User -> Controller -> Model -> View
- MVVM – Model View ViewModel
  - Model: dữ liệu và nghiệp vụ
  - View: giao diện
  - ViewModel: trạng thái và logic trình bày
  - Điểm chính: View <-> ViewModel qua DataBinding
- 11

## Slide 12

- Mẫu client-server: use cases
- Email system
- Online gaming
- Remote File Storage
- 12

## Slide 13

- Mẫu hướng sự kiện
- Nhấn mạnh giao tiếp giữa các thành phần thông qua các sự kiện bất đồng bộ, được kích hoạt bởi hoạt động của người dùng
- 13

## Slide 14

- Kiến trúc phần mềm hệ thống
- Phân tách modules/subsystems
  - Core modules
  - Extended modules
- 14

![Slide 14 - Hình 1](images/Lesson5-AM/slide_14_img_1.png)
![Slide 14 - Hình 2](images/Lesson5-AM/slide_14_img_2.jpg)

## Slide 15

- Kiến trúc phần mềm hệ thống
- Kiến trúc phân tầng
  - Mô hình 2/3/nhiều lớp
  - Ứng dụng Web
  - Các Platforms
- 15

![Slide 15 - Hình 1](images/Lesson5-AM/slide_15_img_1.png)

## Slide 16

- Kiến trúc phần mềm hệ thống
- Mô hình MVC – Model, View, Controller
- 16

![Slide 16 - Hình 1](images/Lesson5-AM/slide_16_img_1.png)

## Slide 17

- Thí dụ 1 kiến trúc Web
- 17
- https://engineering.videoblocks.com/web-architecture-101-a3224e126947

![Slide 17 - Hình 1](images/Lesson5-AM/slide_17_img_1.png)

## Slide 18

- Kiến trúc trục tích hợp
- 18

![Slide 18 - Hình 1](images/Lesson5-AM/slide_18_img_1.png)