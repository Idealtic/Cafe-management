# Lesson11-Usecase Design


## Slide 1

- Phân tích thiết kế hệ thống
- Thiết kế UseCase

## Slide 2

- Nội dung
- Mô tả sự tương tác giữa các phần tử
- Đơn giản hóa biểu đồ tuần tự sử dụng hệ thống con
- Mô tả hành vi quản lý dữ liệu
- Tinh chỉnh mô tả luồng sự kiện
- Hợp nhất các lớp và các hệ thống con
- 2

## Slide 3

- Thiết kế usecase
- 3
- Supplementary
- Specifications
- Use-Case
- Design
- Use-Case Realization
- (Refined)
- Design Subsystems and Interfaces
- Design Classes
- use-case

## Slide 4

- Mô tả tương tác giữa các đối tượng
- 4
- Class Diagrams
- Use Case
- Collaboration Diagrams
- Use-Case Model
- Design Model
- Use Case
- Use-Case Realization
- Sequence Diagrams
- Hiện thực hóa usecase

## Slide 5

- Chuyển lớp phân tích vào phần tử thiết kế
- 5
- <<boundary>>
- <<control>>
- <<entity>>
- <<boundary>>
- Lớp phân tích
- Phần tử thiết kế

## Slide 6

- Hiện thực hóa usecase
- Nhận diện các đối tượng
- Phân bổ trách nhiệm cho các đối tượng
- Mô hình các thông báo giữa các đối tượng
- Mô tả kết quả xử lý của các message
- Mô hình quan hệ giữa các lớp
- 6
- Class Diagrams
- Sequence Diagrams

## Slide 7

- Các bước hiện thực hóa usecase
- Nhận diện các đối tượng tham dự luồng sự kiện của usecase
- Thể hiện các đối tượng tham dự trong biểu đồ tuần tự
- 7

## Slide 8

- Thể hiện hệ thống con trong biểu đồ tuần tự
- Giao diện
  - Đại diện cho phần tử mô hình nào đó thể hiện giao diện
  - Không có message nào được gửi ra từ giao diện
- Lớp đại diện
  - Thể hiện hệ thống con cụ thể
  - Message có thể gửi ra từ lớp đại diện
- 8
- Object A
- Interface
- Object B
- 1: Message 1
- 2: Message 2
- Object A
- Proxy
- Object B
- 1: Message 1
- 2: Message 2
- X
- Invalid message
- Valid message

## Slide 9

- Thí dụ: tích hợp các giao diện hệ thống con
- 9
- Analysis Classes
- Design Elements
- BillingSystem
- //submit bill()
- <<boundary>>
- Billing System
- <<subsystem>>
- IBillingSystem
- submitBill(forTuition : Double, forStudent : Student)
- CourseCatalogSystem
- //get course offerings()
- <<boundary>>
- Course Catalog
- System
- <<subsystem>>
- ICourseCatalogSystem
- getCourseOfferings(forSemester : Semester, forStudent : Student) : CourseOfferingList
- initialize()

## Slide 10

- Trước khi tích hợp giao diện hệ thống con
- 10
- Analysis class to be replaced with an interface
- : Student
- : RegisterForCoursesForm
- : RegistrationController
- : Schedule
- : Student
- : CourseCatalogSystem
- Student wishes
- to create a new
- schedule
- 1. // create schedule( )
- 1.2. // display course offerings( )
- 1.1. // get course offerings( )
- 1.1.1. // get course offerings(forSemester)
- 1.3. // display blank schedule( )
- 2. // select 4 primary and 2 alternate offerings( )
- 2.1. // create schedule with offerings( )
- 2.1.1. // create with offerings( )
- A blank schedule
- is displayed for the
- students to select
- offerings
- 2.1.2. // add schedule(Schedule)
- At this point, the Submit Schedule subflow is executed
- A list of the available
- course offerings for this
- semester are displayed

## Slide 11

- Sau khi tích hợp giao diện hệ thống con
- 11
- : Student
- : RegisterForCoursesForm
- : RegistrationController
- : Schedule
- : Student
- : ICourseCatalogSystem
- Student wishes
- to create a new
- schedule
- 1. // create schedule( )
- 1.2. // display course offerings( )
- 1.1. // get course offerings( )
- 1.1.1. getCourseOfferings(Semester)
- 1.3. // display blank schedule( )
- 2. // select 4 primary and 2 alternate offerings( )
- 2.1. // create schedule with offerings( )
- 2.1.1. // create with offerings( )
- A blank schedule
- is displayed for the
- Student  to select
- offerings
- 2.1.2. // add schedule(Schedule)
- At this point, the Submit Schedule subflow is executed
- A list of the available
- course offerings for this
- semester are displayed
- Replaced with subsystem interface

## Slide 12

- Tích hợp giao diện
- 12
- ICourseCatalogSystem
- getCourseOfferings()
- initialize()
- (from External System Interfaces)
- <<Interface>>
- RegisterForCoursesForm
- // submit schedule()
- // display course offerings()
- // display schedule()
- // save schedule()
- // create schedule()
- // select 4 primary and 2 alternate offerings()
- // display blank schedule()
- (from Registration)
- <<boundary>>
- Student.
- - name
- - address
- - studentID : int
- // addSchedule()
- // getSchedule()
- // hasPrerequisites()
- // passed()
- (from University Artifacts)
- <<entity>>
- RegistrationController
- // submit schedule()
- // save schedule()
- // create schedule with offerings()
- // getCourseOfferings()
- (from Registration)
- <<control>>
- 0..1
- 0..1
- registrant
- 1
- 1
- Schedule
- semester
- // submit()
- // save()
- // any conflicts?()
- // new()
- (from University Artifacts)
- <<entity>>
- 0..*
- 1
- 0..1
- 0..1
- currentSchedule
- CourseOffering
- number
- startTime
- endTime
- days
- // addStudent()
- // removeStudent()
- // new()
- // setData()
- (from University Artifacts)
- <<entity>>
- 0..*
- 0..4
- primaryCourses
- 0..*
- 0..2
- alternateCourses
- 0..*
- 1
- Subsystem interface

## Slide 13

- Đơn giản hóa biểu đồ tuần tự sử dụng hệ thống con
- Đóng gói các tương tác hệ thống con
  - Các tương tác có thể được mô tả ở một số mức
  - Các tương tác hệ thống con có thể được mô tả trong biểu đồ tương tác của chính nó
- 13

## Slide 14

- Đóng gói tương tác hệ thống con
- Các tương tác trong hệ thống con sẽ được mô hình trong thiết kế hệ thống con
- 14
- InterfaceA
- op1()
- <<subsystem>>
- MySubsystem
- op1()
- <<interface>>
- :InterfaceA

## Slide 15

- Mô tả hành vi quản lý dữ liệu
- Mô hình hóa các giao dịch
- Ghi/đọc/xóa đối tượng
- 15

![Slide 15 - Hình 1](images/Lesson11-Usecase Design/slide_15_img_1.png)

## Slide 16

- Mô hình hóa các giao dịch
- Đảm bảo tính ACID
  - Atomicity
  - Consistency
  - Isolation
  - Durability
- Các lỗi
  - Có thể phải mô tả
  - trong nhiều biểu đồ tuần tự
- 16

![Slide 16 - Hình 1](images/Lesson11-Usecase Design/slide_16_img_1.png)

## Slide 17

- Tinh chỉnh mô tả luồng sự kiện
- 17
- : Actor1
- : ClassA
- : ClassB
- 1: Do Something
- 2: Do Something More
- Scripts can be used to describe the details surrounding these messages.
- Notes can include more information about a particular diagram element
- Script
- Note

## Slide 18

- Hợp nhất các lớp và các hệ thống con
- Tên của các phần tử mô hình nên mô tả chức năng của chúng
- Hợp nhất các phần tử mô hình tương tự nhau
- Sử dụng thừa kế để trừu tượng hóa các phần tử mô hình
- Đảm bảo các phần tử mô hình và các luồng sự kiện nhất quán
- 18