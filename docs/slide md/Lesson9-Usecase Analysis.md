# Lesson9-Usecase Analysis


## Slide 1

- Phân tích thiết kế hệ thống
- Phân tích trường hợp sử dụng

## Slide 2

- Nội dung
- Giới thiệu
- Bổ sung mô tả
- Tìm kiếm các lớp
- Phân phối hành vi tới lớp
- Mô tả trách nhiệm lớp
- Mô tả thuộc tính và liên kết
- Mô tả tính chất cơ chế phân tích
- Hợp nhất các lớp phân tích
- 2

## Slide 3

- Phân tích usecase
- 3
- Supplementary
- Specifications
- Glossary
- Use-Case
- Analysis
- Project Specific
- Guidelines
- Use-Case Realization
- Analysis Model
- Use-Case Model
- Analysis Classes
- Software
- Architecture
- Document

## Slide 4

- Lớp phân tích
- 4
- Use Cases
- AnalysisClasses
- Source
- Code
- Exec
- DesignElements
- Use-Case Analysis

## Slide 5

- Lớp
- Một sự trừu tượng hóa cụ thể
- Mô tả nhóm các đối tượng cùng:
  - Thuộc tính
  - Hành vi
  - Quan hệ
  - Ngữ nghĩa
- 5
- Class Name
- Attributes
- Operations
- Professor
- name
- ProfessorId : UniqueId
- create()
- save()
- delete()
- change()

## Slide 6

- Hiện thực hóa usecase
- 6
- Class Diagrams
- Use Case
- Collaboration Diagrams
- Use-Case Model
- Design Model
- Use Case
- Use-Case Realization
- Sequence Diagrams

## Slide 7

- Bổ sung mô tả usecase
- 7
- Hệ thống hiển thị danh sách các khóa học
- Hệ thống nhận và trình bày danh sách các khóa học từ CSDL hiện có về danh mục khóa học.

![Slide 7 - Hình 1](images/Lesson9-Usecase Analysis/slide_7_img_1.png)

## Slide 8

- Phát hiện các lớp từ hành vi của usecase
- Hành vi của một usecase phải được phân bổ vào các lớp phân tích
- 8

## Slide 9

- Lớp phân tích
- 9
- System boundary
- Use-case behavior coordination
- System information
- <<boundary>>
- <<control>>
- <<entity>>
- System information
- <<entity>>
- System boundary
- <<boundary>>

## Slide 10

- Lớp biên
- Trung gian giữa giao diện và đối tượng ngoài hệ thống
- Có thể thuộc các dạng:
  - Lớp giao diện người dùng
  - Lớp giao diện hệ thống
  - Lớp giao diện thiết bị
- Một lớp biên cho mỗi cặp tác nhân/usecase
- 10
- Analysis class stereotype

## Slide 11

- Vai trò của lớp biên
- 11
- Mô hình tương tác giữa hệ thống và môi trường
- Actor 1
- <<boundary>>
- <<control>>
- <<boundary>>
- <<entity>>
- <<entity>>
- Actor 2

## Slide 12

- Thí dụ tìm lớp biên
- Một lớp biên cho mỗi cặp tác nhân/usecase
- 12
- Student
- Course Catalog System
- Register for Courses
- RegisterForCoursesForm
- CourseCatalogSystem

## Slide 13

- Chỉ dẫn đối với lớp biên
- Lớp giao diện người dùng
  - Tập trung vào thông tin được thể hiện, không vào GUI
- Lớp giao diện hệ thống/thiết bị
  - Tập trung vào xác định các giao thức
  - Không tập trung vào giao thức được thể hiện thế nào
- 13

## Slide 14

- Lớp thực thể
- Các trừu tượng chính của hệ thống
- 14
- Glossary
- Business-Domain
- Model
- Độc lập với môi trường
- Analysis class stereotype
- Use Case
- Architectural Analysis Abstractions

## Slide 15

- Vai trò của lớp thực thể
- 15
- Lưu trữ và quản lý thông tin trong hệ thống
- Actor 1
- <<boundary>>
- <<control>>
- <<boundary>>
- <<entity>>
- <<entity>>
- Actor 2

## Slide 16

- Thí dụ lớp thực thể
- 16
- Student
- Schedule
- CourseOffering

## Slide 17

- Lớp điều khiển
- Phối hợp hành vi của usecase
  - Các usecase phức tạp thường đòi hỏi nhiều lớp điều khiển
- 17
- Use Case
- Phụ thuộc usecase, độc lập môi trường
- Analysis class stereotype

## Slide 18

- Vai trò của lớp điều khiển
- 18
- Phối hợp các hành vi của usecase
- Actor 1
- <<boundary>>
- <<control>>
- <<boundary>>
- <<entity>>
- <<entity>>
- Actor 2

## Slide 19

- Thí dụ lớp điều khiển
- Nói chung, xác định mỗi lớp điều khiển cho 1 usecase
  - Tiếp tục phân tích, nếu lớp điều khiển phức tạp, có thể tách nó thành nhiều lớp
- 19
- Student
- Course Catalog
- System
- Register for Courses
- RegistrationController

## Slide 20

- Lớp phân tích
- 20
- Student
- Course Catalog
- System
- Register for Courses
- Use-Case Model
- Design Model
- RegisterForCoursesForm
- CourseCatalogSystem
- Student
- Schedule
- CourseOffering
- RegistrationController

## Slide 21

- Phân bổ hành vi usecase tới các lớp
- Đối với mỗi luồng sự kiện của usecase
  - Nhận diện các lớp phân tích
  - Phân bổ trách nhiệm của usecase tới các lớp
  - Mô hình tương tác của các lớp phân tích trong các biểu đồ tương tác
- 21
- Use Case
- Use-Case Realization
- Collaboration Diagrams
- Sequence Diagrams

## Slide 22

- Hướng dẫn phân bổ
- Lớp biên
  - Hành vi trao đổi thông tin với tác nhân
- Lớp thực thể
  - Hành vi đóng gói dữ liệu trong các trừu tượng
- Lớp điều khiển
  - Hành vi điều khiển luồng sự kiện
- Dữ liệu nên đi cùng chức năng
- 22

## Slide 23

- Biểu đồ tuần tự
- 23
- 1: PerformResponsibility
- Client Object
- Supplier Object
- Message
- :Client
- :Supplier
- Focus of Control
- Reflexive Message
- Object Lifeline
- 1.1: PerformAnotherResponsibility
- Hierarchical Message
- Numbering

## Slide 24

- Thí dụ
- 24
- : Student
- : RegisterForCoursesForm
- : RegistrationController
- : Schedule
- : Student
- : Course Catalog
- : CourseCatalogSystem
- A list of the available
- course offerings for this
- semester are displayed
- Create a new
- schedule
- 1: // create schedule( )
- 5: // display course offerings( )
- 2: // get course offerings( )
- 3: // get course offerings(forSemester)
- 6: // display blank schedule( )
- Sequence Diagram: Register for
- Courses / Register for Courses - Basic
- Flow (Submit Schedule)
- 7: // select 4 primary and 2 alternate offerings( )
- 8: // create schedule with offerings( )
- 9: // create with offerings( )
- A blank schedule
- is displayed for the
- students to select
- offerings
- 10: // add schedule(Schedule)
- 4: // get course offerings( )
- At this point, the Submit Schedule sub-flow is executed.

## Slide 25

- Biểu đồ cộng tác
- 25
- PerformResponsibility
- Client Object
- Supplier Object
- Message
- Link
- :Client
- :Supplier

## Slide 26

- Thí dụ biểu đồ cộng tác
- 26
- : Student
- : RegisterForCoursesForm
- : RegistrationController
- : Schedule
- : Student
- : CourseCatalogSystem
- 5: // display course offerings( )
- 6: // display blank schedule( )
- 1: // create schedule( )
- 7: // select 4 primary and 2 alternate offerings( )
- 2: // get course offerings( )
- 8: // create schedule with offerings( )
- 9: // create with offerings( )
- 3: // get course offerings(forSemester)
- 10: // add schedule(Schedule)
- 4: // get course offerings( )
- : Course Catalog

## Slide 27

- Có thể cần nhiều biểu đồ tương tác
- 27
- Alternate Flow 4
- Alternate Flow 5
- Alternate Flow n
- Alternate Flow 1
- Alternate Flow 2
- Alternate Flow 3
- AF1
- AF2
- AF3
- Basic Flow

## Slide 28

- Mô tả trách nhiệm của lớp
- 28
- // PerformResponsibility
- :Client
- :Supplier
- Supplier
- // PerformResponsibility
- Interaction Diagram
- Class Diagram

## Slide 29

- Thí dụ
- 29
- Student
- // get tuition()
- // add schedule()
- // get schedule()
- // delete schedule()
- // has pre-requisites()
- <<entity>>
- RegistrationController
- // get course offerings()
- // get current schedule()
- // delete current schedule()
- // submit schedule()
- // is registration open?()
- // save schedule()
- // create schedule with offerings()
- // update schedule with new selections()
- <<control>>
- CourseCatalogSystem
- // get course offerings()
- <<boundary>>
- RegisterForCoursesForm
- // display course offerings()
- // display blank schedule()
- // update offering selections()
- <<boundary>>
- Schedule
- // commit()
- // select alternate()
- // remove offering()
- // level()
- // cancel()
- // get cost()
- // delete()
- // submit()
- // save()
- // any conflicts?()
- // create with offerings()
- // update with new selections()
- <<entity>>

## Slide 30

- Mô tả thuộc tính và liên kết
- 30
- ClassName
- <<stereotype>>
- Attribute : Type = InitValue
- Attribute : Type = InitValue
- Attribute : Type = InitValue
- attribute
- Trong giai đoạn phân tích, không tập trung vào kiểu thuộc tính
- CourseOffering
- number : String = "100"
- startTime : Time
- endTime : Time
- days : Enum
- numStudents : Int
- <<entity>>

## Slide 31

- Tìm thuộc tính
- Tính chất của lớp xác định
- Thông tin duy trì bởi lớp
- Các “danh từ” mà không chuyển thành lớp
- 31

## Slide 32

- Liên kết
- Quan hệ ngữ nghĩa giữa 2 hay nhiều lớp
- Quan hệ cấu trúc xác định liên kết giữa các đối tượng của một lớp với các đối tượng của các lớp khác
- 32
- Course
- <<entity>>
- Student
- <<entity>>
- Schedule
- <<entity>>

## Slide 33

- Tìm liên kết
- 33
- PerformResponsibility
- Link
- Association
- Collaboration
- Diagram
- Class
- Diagram
- 0..*
- Prime suppliers
- 0..*
- Client
- Supplier
- :Client
- :Supplier
- Client
- Supplier
- PerformResponsibility()
- Relationship for every link!

## Slide 34

- Liên kết và tổ hợp
- Tổ hợp
- Liên kết
- 34
- Car
- Door
- 0..2,4
- 1
- Car
- Door
- 0..2,4
- 1

## Slide 35

- Mô tả tính chất cơ chế phân tích
- Thí dụ
- Cơ chế lưu trữ của lớp Schedule:
  - Granularity: 1 to 10 Kbytes per product
  - Volume: up to 2,000 schedules
  - Access frequency
    - Create: 500 per day
    - Read: 2,000 access per hour
    - Update: 1,000 per day
    - Delete: 50 per day
  - Các tính chất khác
- 35

## Slide 36

- Hợp nhất các lớp phân tích
- 36
- Register for Courses
- Close Registration
- Student
- Course
- Offering
- Course
- Offering
- Student
- CloseRegistration
- Controller
- Registration
- Controller
- CloseRegistration
- Form
- Course
- Catalog
- System
- Schedule
- Course
- Catalog
- System
- Course
- Offering
- Schedule
- Registration
- Controller
- Student
- CloseRegistration
- Controller
- Schedule
- Course
- Catalog
- System
- Billing
- System
- RegisterFor
- CoursesForm
- RegisterFor
- CoursesForm
- Billing
- System
- CloseRegistration
- Form