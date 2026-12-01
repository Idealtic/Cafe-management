# Lesson8-Architecture Analysis


## Slide 1

- Phân tích thiết kế hệ thống
- Phân tích kiến trúc

## Slide 2

- Nội dung
- Khái niệm
- Xác định tổ chức mức cao của các hệ thống con
- Nhận diện các cơ chế phân tích
- Xác định các trừu tượng chính
- Tạo các hiện thực hóa use-case
- 2

## Slide 3

- Phân tích kiến trúc
- 3
- Supplementary
- Specification
- Glossary
- Use-Case Model
- Architectural
- Analysis
- Design Model
- Reference
- Architecture
- Deployment Model
- Vision
- Document
- Software
- Architecture Doc
- Project-Specific
- Guidelines

## Slide 4

- Khái niệm gói
- Gói (package) là cơ chế mục đích chung để tổ chức các phần tử vào các nhóm
- Là phần tử mô hình mà chứa các phần tử khác
- Gói có thể được sử dụng:
  - Để tổ chức mô hình đang phát triển
  - Như một đơn vị quản lý cấu hình.
- 4
- University
- Artifacts

## Slide 5

- Khái niệm phụ thuộc
- Gói có thể có quan hệ phụ thuộc vào gói khác
  - Thay đổi gói Supplier có thể ảnh hưởng gói Client.
  - Gói Client package không thể được dùng độc lập bởi nó phụ thuộc vào gói Supplier.
- 5
- Client Package
- Supplier
- Package
- Quan hệ phụ thuộc

## Slide 6

- Tránh phụ thuộc vòng
- 6
- C
- A
- B
- A
- B
- C
- A'
- A
- B

## Slide 7

- Mẫu và khung (pattern & framework)
- Mẫu: cung cấp 1 giải pháp chung cho một vấn đề chung trong một ngữ cảnh nào đấy
- Khung: xác định cách tiếp cận tổng quát để giải quyết vấn đề. Cung cấp một giải pháp khung mà trong đó chi tiết của nó là các mẫu
- 7

## Slide 8

- Mẫu thiết kế
- Mẫu thiết kế là một giải pháp cho vấn đề thiết kế
  - Mô tả vấn đề thiết kế
  - Mô tả giải pháp cho vấn đề
  - Thảo luận giải pháp và các thỏa hiệp khi áp dụng mẫu
- Các mẫu thiết kế cung cấp khả năng sử dụng lại các thiết kế thành công
- 8
- Structural Aspect
- Behavioral Aspect
- ParameterizedCollaboration
- Pattern Name
- TemplateParameters

## Slide 9

- Mẫu kiến trúc
- Mẫu kiến trúc thể hiện lược đồ tổ chức cấu trúc nền tảng của hệ thống phần mềm. Nó cung cấp tập các hệ thống con, xác định các hành vi của chúng, các luật và các chỉ dẫn tổ chức các quan hệ giữa chúng.
- Một số mẫu như:
  - Layers
  - MVC
  - Pipes and Filters
  - BlackBoard
- 9

## Slide 10

- Tiếp cận phân tầng
- 10
- General functionality
- Specific functionality
- Distinct application subsystems that make up an application — contains the value adding software  developed by the organization.
- Business specific — contains a number of reusable subsystems specific to the type of business.
- Middleware — offers subsystems for utility classes and platform-independent services for distributed object computing in heterogeneous environments and so on.
- System software — contains the software for the actual infrastructure such as operating systems, interfaces to specific hardware, device drivers, and so on.
- Application Subsystems
- Business-Specific
- Middleware
- System Software

## Slide 11

- Mẫu kiến trúc Layers
- 11
- Equipment and
- customer-specific
- code
- Processes and other application code
- Major abstractions, classes, etc.
- Mechanisms,
- services
- H/W specific code, O/S specific code, general-purpose code (for example, ORB, MQS)
- 5
- 4
- 3
- 2
- 1
- Application
- Application
- Framework
- Infrastructure

## Slide 12

- Mô hình hóa các tầng kiến trúc
- Các tầng kiến trúc được mô hình hóa sử dụng mẫu gói (stereotyped package)
- <<layer>> stereotype
- 12
- Package Name
- <<layer>>

## Slide 13

- Thí dụ: tổ chức mức cao của mô hình
- 13
- Application
- <<layer>>
- Business Services
- <<layer>>

## Slide 14

- Cơ chế kiến trúc (mechanism)
- 14
- Architect
- Supplementary
- Specification
- Use-Case Model
- Mechanisms
- COTS ProductsDatabasesIPC Technologyetc.
- “realized by client classes using”
- “responsible for”
- “constrained by”
- Đòi hỏi chức năng
- Môi trường thể hiện

## Slide 15

- Cơ chế kiến trúc
- Ba nhóm cơ chế kiến trúc
  - Cơ chế phân tích (khái niệm)
  - Cơ chế thiết kế (cụ thể)
  - Cơ chế thể hiện (thực tế)
- 15

## Slide 16

- Một số cơ chế phân tích
- Persistency
- Communication (IPC and RPC)
- Message routing
- Distribution
- Transaction management
- Process control and synchronization (resource contention)
- Information exchange, format conversion
- Security
- Error detection / handling / reporting
- Redundancy
- Legacy Interface
- 16

## Slide 17

- Mô tả cơ chế phân tích
- 17
- Classes
- Parsing
- Authentication
- Communication
- Persistency
- Analysis Mechanisms
- Flight
- Aircraft
- Mission
- Schedule
- Route
- Load
- Thành lập danh sách cơ chế phân tích
- Vẽ ánh xạ từ các lớp tới các cơ chế phân tích
- Nhận diện các tính chất của cơ chế phân tích
- Mô hình sử dụng biểu đồ cộng tác

## Slide 18

- Nhận diện các trừu tượng chính
- Key abstraction là khái niệm. Nó thường được bộc lộ trong các yêu cầu
- Các nguồn key abstractions
- 18
  - Tri thức trong lĩnh vực
  - Các yêu cầu
  - Bảng từ vựng
  - Mô hình nghiệp vụ

## Slide 19

- Xác định các trừu tượng chính
- Xác định các quan hệ lớp phân tích
- Mô tả các lớp phân tích và các quan hệ trong biểu đồ lớp
  - Bao gồm cả các mô tả
  - ngắn gọn về các lớp phân tích
- Ánh xạ các lớp phân tích tới
- các cơ chế phân tích
- 19

## Slide 20

- Thí dụ: các trừu tượng chính
- 20
- Student
- Professor
- Schedule
- CourseCatalog
- Course
- CourseOffering

## Slide 21

- Tạo các hiện thực hóa use-case
- 21
- Class Diagrams
- Use Case
- Collaboration Diagrams
- Use Case
- Use-Case Realization
- Sequence Diagrams
- Use-Case Model
- Design Model

## Slide 22

- Giá trị của các use-case realization
- Liên kết từ phân tích & thiết kế ngược lại yêu cầu
- 22
- Use Case
- Analysis & Design
- Requirements
- Use-Case
- Realization