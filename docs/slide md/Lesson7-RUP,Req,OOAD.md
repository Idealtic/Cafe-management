# Lesson7-RUP,Req,OOAD


## Slide 1

- Phân tích thiết kế hệ thống
- Quy trình phát triển RUP, xác định yêu cầu và phân tích thiết kế theo phương pháp hướng đối tượng

## Slide 2

- Nội dung
- Quy trình phát triển
- Xác định yêu cầu
- Phân tích và thiết kế theo PPHĐT
- 2

## Slide 3

- Quy trình RUP (Rational Unified Process)
- 3
- Develop Iteratively
- Manage Requirements
- Use Component Architectures
- Model Visually (UML)
- Continuously Verify Quality
- Manage Change
- Best Practices
- Process Made Practical

![Slide 3 - Hình 1](images/Lesson7-RUP,Req,OOAD/slide_3_img_1.png)
![Slide 3 - Hình 2](images/Lesson7-RUP,Req,OOAD/slide_3_img_2.png)

## Slide 4

- Quy trình RUP
- 4

![Slide 4 - Hình 1](images/Lesson7-RUP,Req,OOAD/slide_4_img_1.png)

## Slide 5

- Mục tiêu của các pha
- 5

![Slide 5 - Hình 1](images/Lesson7-RUP,Req,OOAD/slide_5_img_1.png)

## Slide 6

- Phân bổ nhân sự và thời gian
- 6

![Slide 6 - Hình 1](images/Lesson7-RUP,Req,OOAD/slide_6_img_1.png)

## Slide 7

- Xác định yêu cầu
- 7

![Slide 7 - Hình 1](images/Lesson7-RUP,Req,OOAD/slide_7_img_1.png)

## Slide 8

- Xác định yêu cầu
- 8
- Mục đích của xác định yêu cầu là:
- Lập thỏa thuận với khách hàng về việc hệ thống cần phải làm gì.
- Làm cho người phát triển hiểu hơn về các yêu cầu của hệ thống.
- Hạn chế phạm vi của hệ thống.
- Là cơ sở cho việc lập kế hoạch và các vòng lặp.
- Là cơ sở cho việc ước tính giá và thời gian phát triển hệ thống.
- Xác định giao diện người dùng của hệ thống.

![Slide 8 - Hình 1](images/Lesson7-RUP,Req,OOAD/slide_8_img_1.png)

## Slide 9

- Các tài liệu xác định yêu cầu
- 9
- Supplementary
- Specification
- Glossary
- Use-Case Specifications
- ...
- Use-Case Model
- Actors
- Use Cases

## Slide 10

- Các khái niệm chính của mô hình Use-case
- Tác nhân là người hay hệ thống nào đó có tương tác với hệ thống đang xây dựng
- Use-case là tuần tự các hoạt động mà hệ thống thực hiện nhằm đạt được kết quả có giá trị cho tác nhân cụ thể
- 10
- Actor
- UseCase

## Slide 11

- Mô hình use-case
- Mô hình mô tả các đòi hỏi chức năng của hệ thống dưới dạng các use-case
- 11
- View Report Card
- Student
- Register for Courses
- Login

## Slide 12

- Thí dụ một mô hình use-case
- 12
- View Report Card
- Student
- Register for Courses
- Login
- Select Courses to
- Teach
- Submit Grades
- Professor
- Registrar
- Billing System
- Maintain Professor
- Information
- Maintain Student
- Information
- Close Registration
- Course Catalog

## Slide 13

- Đặc tả use-case
- 13
- Tên
- Mô tả ngắn gọn
- Luồng các sự kiện
- Các quan hệ
- Các biểu đồ hoạt động
- Các yêu cầu đặc biệt
- Tiền điều kiện
- Hậu điều kiện
- Các biểu đồ khác
- Use-Case Specifications
- ...
- Use-Case Model
- Actors
- Use Cases

## Slide 14

- Luồng sự kiện
- Một luồng chính
- Một vài luồng phụ
  - Các biến thể
  - Các kỳ dị
  - Luồng ngoại lệ
- 14

## Slide 15

- Kịch bản
- Kịch bản là một thể hiện cụ thể của use-case
- 15

## Slide 16

- Biểu đồ hoạt động
- Biểu đồ hoạt động trong mô hình use-case có thể được sử dụng để mô tả các hoạt động của một use-case. Nó mô tả luồng điều khiển từ hoạt động này tới hoạt động khác.
- 16
- Activity1
- Activity2
- Activity3

## Slide 17

- Thí dụ một biểu đồ hoạt động
- 17
- Activity State
- Synchronization
- Bar (Fork)
- Guard
- Condition
- Synchronization
- Bar (Join)
- Decision
- Concurrent Threads
- Transition
- Select Course
- [ add  course ]
- Check
- Schedule
- Check
- Pre-requisites
- Assign to
- Course
- Resolve
- Conflicts
- Update
- Schedule
- Delete Course
- [ checks completed ]
- [ checks failed ]
- [ delete course ]

## Slide 18

- Bảng từ vựng và các đặc tả bổ sung
- Chức năng
- Tính khả dụng
- Tính tin cậy
- Hiệu năng
- Khả năng hỗ trợ
- Các ràng buộc thiết kế
- 18
- Glossary
- Supplementary
- Specification

## Slide 19

- Phân tích & Thiết kế
- 19
- Mục đích của phân tích và thiết kế là:
- Chuyển đổi các yêu cầu vào các thiết kế của hệ thống tương lai.
- Phát triển kiến trúc mạnh cho hệ thống.
- Điều chỉnh thiết kế để phù hợp với môi trường, thiết kế đạt hiệu năng.

![Slide 19 - Hình 1](images/Lesson7-RUP,Req,OOAD/slide_19_img_1.png)

## Slide 20

- Phân tích và thiết kế
- 20
- Supplementary
- Specification
- Use-Case Model
- Design Model
- Data Model
- Architecture
- Document
- Analysis and Design
- Glossary

## Slide 21

- PTTK theo phương pháp hướng đối tượng
- 21
- Design Classes
- Subsystems
- Use Cases
- Analysis Classes
- Bottom
- Up
- Top
- Down
- (Define a
- middle level)
- Analysis and Design

## Slide 22

- Mô hình 4+1
- 22
- Process View
- Deployment View
- Logical View
- Use-Case View
- Implementation View
- End-user
- Functionality
- Programmers
- Software management
- Performance
- Scalability
- Throughput
- System integrators
- System topology
- Delivery, installation
- communication
- System engineering
- Analysts/Designers
- Structure

## Slide 23

- Hiện thực hóa các use-case
- 23
- Class Diagrams
- Use Case
- Collaboration Diagrams
- Use-Case Model
- Design Model
- Use Case
- Use-Case Realization
- Sequence Diagrams

## Slide 24

- Phân tích và thiết kế trong tiến trình lặp
- 24
- Iteration n
- Iteration n + 1
- Use Case A
- Scenarios 1 & 2
- Use-Case
- Realization A
- Start of
- iteration
- End of
- iteration
- Use Case B
- Scenario 1
- Use-Case
- Realization A
- Use Case A
- Scenario 3
- Use-Case
- Realization B