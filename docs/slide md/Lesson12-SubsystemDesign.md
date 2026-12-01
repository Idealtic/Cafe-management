# Lesson12-SubsystemDesign


## Slide 1

- Phân tích thiết kế hệ thống
- Thiết kế hệ thống con

## Slide 2

- Nội dung
- Phân bổ hành vi của hệ thống con tới các phần tử của nó
- Tài liệu hóa các phần tử của hệ thống con
- Mô tả sự phụ thuộc của hệ thống con
- 2

## Slide 3

- Thiết kế hệ thống con
- 3
- Subsystem
- Design
- Design Subsystems
- and Interfaces
- Design Classes
- Project Specific
- Guidelines

## Slide 4

- Hệ thống con
- Thể hiện 1 hay nhiều giao diện (xác định hành vi của nó)
- 4
- <<subsystem>>
- Subsystem Name
- Interface
- Subsystem
- <<subsystem>>
- Subsystem Name
- Interface
- Realization (Canonical form)
- Realization (Elided form)
- <<interface>>
- Interface

## Slide 5

- Các trách nhiệm của hệ thống con
- Trách nhiệm của hệ thống con được xác định bởi các hàm (hoạt động) trong giao diện của nó
- Các hàm giao diện có thể được hiện thực hóa bởi:
  - Các phương thức của lớp trong
  - Các phương thức của hệ thống con của nó
- 5
- CourseCatalogSystem
- <<subsystem>>
- ICourseCatalogSystem
- getCourseOfferings()
- <<interface>>
- subsystem responsibility

## Slide 6

- Phân bổ trách nhiệm của hệ thống con
- Nhận diện các phần tử thiết kế (mới hay sử dụng lại – lớp, hệ thống con)
- Phân bổ trách nhiệm của hệ thống con tới các phần tử thiết kế này
- Tích hợp các cơ chế
- Tài liệu sự cộng tác của các phần tử thiết kế
  - Một hoặc nhiều biểu đồ cộng tác cho mỗi hoạt động giao diện
  - Biểu đồ lớp mô tả quan hệ giữa các phần tử thiết kế
- 6

## Slide 7

- Thí dụ: biểu đồ tuần tự hệ thống con
- 7
- Internal subsystem interactions
- Subsystem responsibility
- Subsystem
- Client
- Subsystem
- Proxy
- Design
- Element1
- Design
- Element2
- performResponsibility( )
- Op1( )
- Op3( )
- Op2( )
- Op4( )
- Subsystem interface not shown

## Slide 8

- Thí dụ
- 8
- : Registrar
- : RegisterForCourses
- Form
- : Schedule
- : Student
- : ICourseCatalog
- System
- : Registration
- Controller
- A blank schedule
- displayed for the
- students to select
- offerings
- A list of the
- available course
- offerings for this
- semester…
- Student wishes to
- create a new
- schedule
- 1://create schedule( )
- 2://get course offerings( )
- 4://display course offerings( )
- 5://display blank schedule( )
- 3://get course offerings( )
- 6://select 4 primary and 2 alternate offerings( )
- 7://create schedule with offerings( )
- 8://create with offerings( )
- 9://add schedule(Schedule)
- Legacy RDBMS Database Access
- Subsystem interface
- Subsystem responsibility

## Slide 9

- 9
- Subsystem Proxy
- CourseCatalog
- System Client
- : CourseCatalog
- System
- : DBCourse
- Offerring
- : Course
- Offering
- :CourseOffering
- List
- : ResultSet
- : Course Catalog
- : Statement
- : Connection
- 1. getCourseOfferings(Semester)
- 1.1. read(string)
- 1.1.1. createStatement( )
- 1.1.2. executeQuery(String)
- sql statement is passed in
- specifying the search criteria
- course offerings in the
- current semester
- 1.1.4. new( )
- Repeat these operations for each element returned from the executeQuery() command.
- The CourseOfferingList is loaded with the data retrieved from the database.
- The getData and setData
- operations are called for each attribute in the each retrieved class instance.
- 3. setData( )
- Create a list to hold all
- retrieved course offerings
- Add the retrieved course
- offering to the list to be returned
- 2. getString( )
- 1.1.3. new( )
- 4. add(CourseOffering)
- 1.1.2.1. // executeQuery( )
- Retrieve all available course
- offerings for the current
- semester
- RDBMSRead

## Slide 10

- Thí dụ
- 10
- subsystem interface
- : Registrar
- : CloseRegistration
- Form
- : Course
- Offering
- : Schedule
- : Student.
- : Ibilling
- System
- : ICourseCatalog
- System
- : CloseRegistration
- Controller
- Close
- registration for
- each course
- offering
- Retrieve a list of course
- offerings for the current
- semester
- If the maximum number of
- selected primary courses have
- not been committed, select
- alternate course offerings).
- Currently assuming tuition based on
- number of offerings taken and certain
- attributes of students.  If different offerings
- get different prices this will change slightly.
- Repeat twice this
- is for simplicity;
- realistically, an
- indefinite number
- of iterations could
- occur)
- Finally commit or
- cancel the course
- offering once all
- leveling has occurred
- 1. // close registration( )
- 2. // close registration( )
- 2.2. // close registration( )
- 1.1. // is registration open?( )
- 2.6. submitBill(Student, double)
- 2.3. // level( )
- 2.1. getCourseOfferings(Semester)
- 2.4. // close( )
- 2.5. getTuition( )
- subsystem responsibility
- do the actual billing to the
- student for the schedule.
- Send student and tuition to
- the Billing System, which will

## Slide 11

- Thí dụ biểu đồ tương tác hệ thống con Billing
- 11
- Subsystem Proxy
- Billing System
- Client
- : BillingSystem
- : StudentBillingTransaction
- :BillingSystemInterface
- : Billing System
- : Student
- 1. submitBill(Student, double)
- 1.1. create(Student, double)
- 1.2. submit(StudentBillingTransaction)
- 1.1.1. // get contact info( )
- Retrieve the
- information that must
- be included on the bill
- 1.2.1. // open connection( )
- 1.2.2. // process transaction( )
- 1.2.3. // close connection( )

## Slide 12

- Tài liệu hóa các phần tử hệ thống con
- 12
- Subsystem Proxy
- Subsystem Interface
- ICourseCatalogSystem
- getCourseOfferings(forSemester : Semester) : CourseOfferingList
- (from External System Interfaces)
- <<Interface>>
- 1
- 1
- CourseOfferingList
- new()
- add()
- (from University Artifacts)
- 1
- 0..*
- CourseOffering
- new()
- setData()
- (from University Artifacts)
- <<Entity>>
- Statement
- executeQuery()
- executeUpdate()
- (from java.sql)
- Connection
- createStatement()
- (from java.sql)
- ResultSet
- getString()
- (from java.sql)
- DBCourseOfferring
- create() : CourseOffering
- read(searchCriteria : string) : CourseOfferingList
- CourseCatalogSystem
- getCourseOfferings(forSemester : Semester) : CourseOfferingList
- <<subsystem proxy>>

## Slide 13

- Thí dụ hệ thống con Billing
- 13
- Subsystem Interface
- 0..1
- 1
- Subsystem Proxy
- StudentBillingTransaction
- create(forStudent : Student, forAmount : double)
- Student
- // get contact info()
- (from University Artifacts)
- <<Entity>>
- BillingSystem
- submitBill(forStudent : Student, forTuition : double)
- <<subsystem proxy>>
- BillingSystemInterface
- submit(theTransaction : StudentBillingTransaction)
- IBillingSystem
- submitBill()
- (from External System Interfaces)
- <<Interface>>

## Slide 14

- Mô tả sự phụ thuộc của hệ thống con
- Hệ thống con phụ thuộc hệ thống con khác
- Hệ thống con phụ thuộc gói
- 14
- Flexible, Preferred
- Server
- Client Support
- <<subsystem>>
- Server Support
- <<subsystem>>
- Use with care
- Client Support
- <<subsystem>>
- SupportingTypes

## Slide 15

- Thí dụ
- 15
- java.sql
- (from Middleware)
- CourseCatalogSystem
- (from Business Services)
- <<subsystem>>
- External System
- Interfaces
- (from Business Services)
- University Artifacts
- (from Business Services)

## Slide 16

- Thí dụ hệ thống con Billing
- 16
- BillingSystem
- (from Business Services)
- <<subsystem>>
- External System
- Interfaces
- (from Business Services)
- University Artifacts
- (from Business Services)