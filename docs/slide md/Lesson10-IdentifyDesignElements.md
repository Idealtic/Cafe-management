# Lesson10-IdentifyDesignElements


## Slide 1

- Phân tích thiết kế hệ thống
- Nhận diện các phần tử thiết kế

## Slide 2

- Nội dung
- Nhận diện các lớp và hệ thống con
- Nhận diện các giao diện hệ thống con
- Nhận diện cơ hội tái sử dụng
- Cập nhật tổ chức của mô hình thiết kế
- Mẫu thiết kế
- 2

## Slide 3

- Chuyển đổi từ các lớp phân tích sang phần tử thiết kế
- 3
- <<boundary>>
- <<control>>
- <<entity>>
- <<boundary>>
- Lớp phân tích
- Phần tử thiết kế

## Slide 4

- Nhận diện các lớp thiết kế
- Lớp phân tích được ánh xạ trực tiếp
  - thành phần tử thiết kế nếu:
  - Nó là lớp đơn giản
  - Nó thể hiện một khái niệm logic đơn
- Lớp phân tích phức tạp có thể
  - Cắt vào nhiều lớp nhỏ hơn
  - Trở thành gói
  - Trở thành hệ thống con
  - Hay tổ hợp của các thành phần khác.
- 4

![Slide 4 - Hình 1](images/Lesson10-IdentifyDesignElements/slide_4_img_1.png)

## Slide 5

- Lớp và gói
- Lớp?
  - Mô tả tập các đối tượng cùng trách nhiệm, quan hệ, hoạt động, thuộc tính và ngữ nghĩa
- Gói?
  - Cơ chế mục đích chung để tổ chức các phần tử vào nhóm
  - Phần tử mô hình mà có thể chứa các phần tử mô hình khác
- 5
- Package
- Name
- Class Name

## Slide 6

- Nhóm các lớp thiết kế vào gói
- Chúng ta tổ chức các phần tử vào các gói dựa trên nhiều tiêu chí như:
  - Các đơn vị cấu hình
  - Phân bổ tài nguyên trong các nhóm phát triển
  - Phản ánh các dạng người dùng
  - Thể hiện các sản phẩm hay dịch vụ
    - đã tồn tại mà hệ thống sử dụng
- 6
- Package C
- Package B
- Package A

## Slide 7

- Mẹo tạo gói – với các lớp biên
- 7
- Nếu các giao diện thường xuyên bị thay đổi
- Nếu các giao diện không thường xuyên bị thay đổi
- Các lớp biên được đặt cùng
- vào một gói
- Lớp biên được gói cùng các lớp
- chức năng liên quan

## Slide 8

- Mẹo tạo gói – các lớp liên quan về chức năng
- Tiêu chuẩn để xác định nếu các gói liên quan về chức năng:
  - Các thay đổi về hành vi hay cấu trúc của một lớp dẫn tới thay đổi ở lớp khác
  - Loại bỏ 1 lớp dẫn tới ảnh hưởng lớp khác
  - Hai đối tượng tương tác với một số lớp thông báo hoặc có trao đổi phức tạp
  - Lớp biên có thể liên quan chức năng với 1 lớp thực thể cụ thể nếu chức năng của lớp biên là thể hiện lớp thực thể
  - Hai lớp tương tác với nhau hoặc bị ảnh hưởng bởi các thay đổi của cùng một tác nhân
  - Hai lớp có quan hệ với nhau
  - Một lớp tạo thể hiện của lớp khác
- 8

## Slide 9

- Mẹo tạo gói – các lớp liên quan về chức năng
- Tiêu chuẩn để xác định hai lớp nên được đặt ở những gói riêng biệt:
  - Hai lớp liên quan tới 2 tác nhân khác nhau không nên đặt chung vào cùng một gói
  - Lớp lựa chọn và lớp bắt buộc không nên đặt chung vào cùng một gói
- 9

## Slide 10

- Phụ thuộc giữa các gói: tính nhìn thấy
- 10
- PackageB
- PackageA
- Public visibility
- Private visibility
- Chỉ các lớp public có thể được tham chiếu tới từ ngoài gói của nó
- Nguyên tắc đóng gói
- A
- B
- Class A1
- Class A2
- Class A3
- + Class B1
- - Class B2

## Slide 11

- Phụ thuộc gói – tham chiếu
- 11
- A
- B
- X
- Các gói không nên tham chiếu lẫn nhau
- Các gói ở tầng thấp không nên phụ thuộc vào tầng cao
- Nói chung các phụ thuộc không nên vượt tầng
- A
- B
- Upper Layer
- Lower Layer
- C
- X
- X = Coupling violation
- X

## Slide 12

- Hệ thống con và giao diện
- Tương tự gói (có thể chứa các phần tử mô hình khác) và tương tự lớp (có hành vi)
- Hiện thực một hoặc nhiều giao diện xác định hành vi của nó
- 12
- Subsystem
- Interface
- Realization (Canonical form)
- Realization (Elided form)
- Subsystem
- Name
- <<subsystem>>
- Interface
- Subsystem
- Name
- <<subsystem>>
- Interface

## Slide 13

- Hệ thống con và giao diện
- Hệ thống con:
  - Đóng gói các hành vi
  - Thể hiện khả năng độc lập với các giao diện rõ ràng (khả năng sử dụng lại)
  - Mô hình nhiều thể hiện biến đổi
- 13
- InterfaceK
- X()
- W()
- <<Interface>>
- SubsystemA
- <<subsystem>>
- SubsystemB
- <<subsystem>>
- ClassA1
- W()
- ClassA2
- X()
- ClassB1
- W()
- Y()
- ClassB2
- X()
- ClassB3
- Z()

## Slide 14

- Gói hay hệ thống con
- 14
- Đóng gói là đặc điểm chính
- Hệ thống con
  - Cung cấp hành vi
  - Đóng gói hoàn chỉnh hành vi của nó
  - Dễ dàng thay thế
- Subsystem A
- <<subsystem>>
- Package B
- ClassB1
- ClassB2
- Client Class
- Gói
  - Không cung cấp hành vi
  - Không đóng gói hoàn chỉnh hành vi của nó
  - Không dễ thay thế

## Slide 15

- Sử dụng hệ thống con
- Các hệ thống con có thể được sử dụng để phân hoạch hệ thống vào các phần có thể độc lập:
  - Đặt hàng, cấu hình hay phân phối
  - Phát triển, khi các giao diện không thay đổi
  - Triển khai trên tập các điểm tính toán
  - Thay đổi mà không làm ảnh hưởng các phần khác
- Các hệ thống con cũng có thể được sử dụng để:
  - Phân hoạch hệ thống vào các đơn vị có thể cung cấp tính bảo mật chặt với các tài nguyên chính
  - Thể hiện các sản phẩm đã có hay các hệ thống ngoài trong quá trình thiết kế (thí dụ các thành phần)
- 15

## Slide 16

- Nhận diện các hệ thống con
- Lớp phân tích có thể chuyển vào hệ thống con:
  - Lớp cung cấp các dịch vụ hay tiện ích phức tạp
  - Lớp biên (giao diện người dùng và giao diện với hệ thống ngoài)
- Các sản phẩm hiện có hay các hệ thống ngoài trong quá trình thiết kế (như các thành phần):
  - Phần mềm trao đổi thông tin
  - Hỗ trợ truy cập CSDL
  - Các dạng và cấu trúc dữ liệu
  - Các tiện ích chung
  - Các sản phẩm ứng dụng cụ thể
- 16
- Subsystem A
- <<subsystem>>
- Subsystem B
- <<subsystem>>
- Subsystem C
- <<subsystem>>

## Slide 17

- Nhận diện hệ thống con
- 17
- ClassA
- Y()
- Z()
- Y()
- Z()
- <<Interface>>
- Subsystem K
- <<subsystem>>
- “Superman
- Class”

![Slide 17 - Hình 1](images/Lesson10-IdentifyDesignElements/slide_17_img_1.png)

## Slide 18

- Nhận diện giao diện hệ thống con
- Mục đích
  - Để nhận diện các giao diện của hệ thống con dựa trên các trách nhiệm của chúng
- Các bước
  - Nhận diện tập các giao diện ứng cử cho tất cả các hệ thống con.
  - Tìm kiếm sự tương tự giữa các giao diện.
  - Xác định các phụ thuộc giao diện.
  - Ánh xạ các giao diện tới các hệ thống con.
  - Xác định hành vi của các giao diện.
  - Đóng gói các giao diện.
- 18

## Slide 19

- Chỉ dẫn giao diện
- Tên giao diện
  - Phản ánh vai trò của nó
- Mô tả giao diện
  - Truyền tải các trách nhiệm
- Xác định các chức năng
  - Tên nên phản ánh các kết quả
  - Mô tả chức năng làm gì, tất cả tham số và kết quả
- Tài liệu giao diện
  - Gói cung cấp thông tin: các biểu đồ tuần tự và trạng thái, kế hoạch test, vv.
- 19

![Slide 19 - Hình 1](images/Lesson10-IdentifyDesignElements/slide_19_img_1.png)

## Slide 20

- Thí dụ
- 20
- Analysis
- Design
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

## Slide 21

- Thí dụ
- 21
- Analysis Class
- Design Element
- CourseCatalogSystem
- BillingSystem
- All other analysis classes map directly to design classes
- CourseCatalogSystem Subsystem
- BillingSystem Subsystem

![Slide 21 - Hình 1](images/Lesson10-IdentifyDesignElements/slide_21_img_1.png)

## Slide 22

- Quy ước mô hình hóa: hệ thống con và giao diện
- 22
- Interfaces start
- with an “I”
- <<subsystem>> package
- <<subsystem proxy>> class
- CourseCatalogSystem
- <<subsystem>>
- ICourseCatalogSystem
- CourseCatalogSystem
- getCourseOfferings()
- initialize()
- <<subsystem proxy>>
- ICourseCatalogSystem
- getCourseOfferings(forSemester : Semester, forStudent : Student) : CourseOfferingList
- initialize()

## Slide 23

- Thí dụ
- 23
- Interface
- defined
- ICourseCatalogSystem
- getCourseOfferings(forSemester : Semester) : CourseOfferingList
- initialize()
- <<Interface>>
- CloseRegistrationController
- // is registration open?()
- // close registration()
- <<control>>
- 0..1
- +courseCatalog
- CourseCatalogSystem
- getCourseOfferings(forSemester : Semester) : CourseOfferingList
- initialize()
- <<subsystem proxy>>
- RegistrationController
- getCurrentSchedule()
- deleteCurrentSchedule()
- submitSchedule()
- saveSchedule()
- getCourseOfferings()
- setSession()
- <<class>> new()
- getStudent()
- <<control>>
- CourseOfferingList
- new()
- add()

## Slide 24

- Thí dụ
- 24
- BillingSystem
- submitBill(forStudent : Student, forTuition : double)
- <<subsystem proxy>>
- IBillingSystem
- submitBill(forTuition : Double, forStudent : Student)
- <<Interface>>
- CloseRegistrationController
- // is registration open?()
- // close registration()
- <<control>>
- 1
- 0..1
- Biller
- 1
- Student.
- <<entity>>

## Slide 25

- Nhận diện cơ hội sử dụng lại
- Mục đích
  - Để nhận diện liệu các hệ thống con hay các thành phần có thể được sử dụng lại dựa trên các giao diện của chúng.
- Các bước
  - Tìm kiếm các giao diện tương tự
  - Biến đổi các giao diện mới để cải tiến khả năng sử dụng lại
  - Thay thế các giao diện ứng cử với các giao diện đã có
  - Ánh xạ hệ thống con ứng cử vào các thành phần đã có
- 25

![Slide 25 - Hình 1](images/Lesson10-IdentifyDesignElements/slide_25_img_1.png)

## Slide 26

- Khả năng sử dụng lại
- Bên trong hệ thống đang phát triển
  - Ghi nhận các thành phần chung giữa các gói hay các hệ thống con
- Bên ngoài hệ thống đang phát triển
  - Các thành phần sẵn dùng thương mại
  - Các thành phần từ ứng dụng được phát triển trước
  - Khôi phục mã các thành phần
- 26
- Software
- $500
- $200

## Slide 27

- Khả năng sử dụng lại bên trong hệ thống
- 27
- ?

## Slide 28

- Cập nhật tổ chức của mô hình thiết kế
- Phần tử thiết kế và kiến trúc
- 28
- Layer 1
- Layer 2
- Layer 3

## Slide 29

- Thí dụ phân hoạch
- 29
- B
- A
- Package A
- Package B
- 1
- 8
- 7
- 6
- 5
- 4
- 3
- 2
- 14
- 13
- 12
- 11
- 10
- 9
- 16
- 17
- 18
- 19
- 15

## Slide 30

- Thí dụ: tầng ứng dụng
- 30
- Registration
- <<layer>>
- Application

## Slide 31

- Thí dụ
- 31
- Security
- GUI Framework
- Secure Interfaces
- Application
- <<layer>>
- Business
- Services
- <<layer>>
- <<layer>>
- Application
- <<layer>>
- Business Services
- University Artifacts
- Registration
- External System
- Interfaces

## Slide 32

- Thí dụ tầng dịch vụ nghiệp vụ
- 32
- CourseCatalogSystem
- <<subsystem>>
- External System
- Interfaces
- University
- Artifacts
- ObjectStore
- Support
- <<layer>>Business Services
- GUI
- Framework
- Secure
- Interfaces
- Security
- <<subsystem>>
- Security
- Manager
- BillingSystem
- <<subsystem>>

## Slide 33

- Thí dụ
- 33
- Middleware
- <<layer>>
- Business
- Services
- <<layer>>
- java.sql
- com.odi
- <<layer>>Middleware
- BillingSystem
- <<subsystem>>
- CourseCatalogSystem
- <<subsystem>>
- External System
- Interfaces
- University
- Artifacts
- ObjectStore
- Support
- <<layer>>Business Services
- GUI
- Framework
- Secure
- Interfaces
- Security
- <<subsystem>>
- Security
- Manager

## Slide 34

- Mẫu thiết kế
- 34
- Khái niệm pattern, framework
- Mẫu: cung cấp 1 giải pháp chung cho một vấn đề chung trong một ngữ cảnh nào đấy
- Mẫu phân tích/thiết kế
  - Cung cấp lời giải cho một vấn đề kỹ thuật phạm vi hẹp
  - Cung cấp một phần của giải pháp
- Khung: xác định cách tiếp cận tổng quát để giải quyết vấn đề. Cung cấp một giải pháp khung mà trong đó chi tiết của nó là các mẫu

## Slide 35

- Mẫu thiết kế
- Mẫu thiết kế cung cấp một lược đồ làm tốt các hệ thống con hay các thành phần phần mềm cũng như quan hệ giữa chúng. Nó mô tả cấu trúc chung của các thành phần mà giải quyết vấn đề thiết kế trong ngữ cảnh cụ thể.
- 35
- Pattern Name
- TemplateParameters

## Slide 36

- Thí dụ mẫu thiết kế lệnh
- 36
- cmd.Process();
- Application
- Menu
- MenuItem
- - label : String
- + Clicked()
- Command
- + Process()
- +menu
- 1
- +items
- 0..*
- 0..*
- 1
- +cmd
- 1

## Slide 37

- 37
- cmd.Process();
- AskUser();
- DoOpen();
- Application
- Menu
- 1
- +menu
- 1
- MenuItem
- - label : String
- + Clicked()
- 0..*
- +items
- 0..*
- Command
- + Process()
- 1
- 1
- +cmd
- OpenCommand
- + Process()

## Slide 38

- 38
- Initialization
- The user selects the Open… menu item
- myapp
- menu
- ocmd :
- OpenCommand
- aNewItem :
- MenuItem
- 2. AddItem("Open...",ocmd)
- 1. OpenCommand( )
- 3. MenuItem("Open...", ocmd)
- A user
- theMenuItem
- cmd :
- Command
- 3. AskUser( )
- 4. DoOpen( )
- 1. Clicked( )
- 2. Process( )

## Slide 39

- 39
- Clicked():
- cmd.Process();
- AskUser();
- DoOpen();
- Application
- Menu
- + AddItem(s : String, c : Command)
- MenuItem
- - label : String
- + Clicked()
- + MenuItem(s : String, c : Command)
- Command
- + Process()
- OpenCommand
- + Process()
- + OpenCommand()
- - AskUser()
- - DoOpen()
- +menu
- 1
- 1
- +items
- 0..*
- 0..*
- 1
- +cmd
- 1
- MenuItem():
- cmd = c;
- label = s;

## Slide 40

- 40
- app
- - Application
- - CloseCommand
- - OpenCommand
- gui
- + Menu
- - MenuItem
- com
- + Command

## Slide 41

- Thể hiện mẫu thiết kế với UML
- 41
- The parameters (stereotype <<role>>) of the collaboration
- ConcreteCommand
- + Process()
- <<role>>
- Client
- <<role>>
- Command
- + Process()
- Invoker
- <<role>>
- Command
- ClientInvokerConcreteCommand

## Slide 42

- Cơ chế thiết kế và thể hiện
- 42
- Analysis
- Design
- Implementation
- Remote Method Invocation (RMI)
- Persistency
- Analysis
- Mechanism
- (Conceptual)
- Design
- Mechanism
- (Concrete)
- Implementation
- Mechanism
- (Actual)
- OODBMS
- RDBMS
- JDBC
- ObjectStore
- Java 1.2 from Sun
- Legacy Data
- New Data
- Distribution
- Persistency

## Slide 43

- Thí dụ: Persistency: RDBMS: JDBC
- 43
- Statement
- executeQuery(sql : String) : ResultSet
- executeUpdate(sql : String) : int
- (from java.sql)
- ResultSet
- getString() : String
- (from java.sql)
- Connection
- createStatement() : Statement
- (from java.sql)
- DriverManager
- getConnection(url, user, pass) : Connection
- (from java.sql)
- DBClass
- create() : PersistentClass
- read(searchCriteria : String)  : PersistentClassList
- update(c : PersistentClass)
- delete(c : PersistentClass)
- <<role>>
- 1
- 1
- PersistencyClient
- (from SamplePersistency Client)
- <<role>>
- PersistentClass
- getData()
- setData()
- command()
- new()
- (from SamplePersistentClass)
- <<role>>
- PersistentClassList
- new()
- add(c: PersistentClass)
- (from SamplePersistentClass)
- <<role>>
- 0..*
- 1
- 0..*
- Roles to be filled by the designer applying the mechanism

## Slide 44

- 44
- : DBClass
- : DriverManager
- 1. getConnection(url, user, pass)
- Initialize

## Slide 45

- Create
- 45
- : Connection
- : Statement
- : PersistencyClient
- : DBClass
- : PersistentClass
- 1. create( )
- 1.1. New()
- 1.2. getData( )
- 1.3. createStatement( )
- 1.4. executeUpdate(String)

## Slide 46

- Read
- 46
- : PersistentClass
- : Connection
- : Statement
- : ResultSet
- : PersistencyClient
- : DBClass
- : PersistentClassList
- 1. read(string)
- 1.1. createStatement( )
- 1.2. executeQuery(string)
- 1.4. new()
- 1.5. getString( )
- 1.6. setData( )
- called for each
- attribute in the
- class
- returns a
- Statement
- 1.3. new( )
- Create a list to hold all
- retrieved data
- 1.7. add(PersistentClass)
- Add the retrieved course offering
- to the list to be returned
- Repeat these operations for each element returned from the executeQuery() command.
- The PersistentClassList is loaded with the data retrieved from the database.
- The SQL statement
- built by the DBClass
- using the given
- criteria is passed to
- executeQuery()
- The criteria used to access data for the persistent class

## Slide 47

- Update
- 47
- : DBClass
- : PersistencyClient
- : PersistentClass
- : Connection
- : Statement
- 1. update(PersistentClass)
- 1.2. createStatement( )
- 1.1. getData( )
- 1.3. executeUpdate(string)
- execute SQL
- statement

## Slide 48

- Delete
- 48
- : PersistencyClient
- : DBClass
- : Connection
- : Statement
- 1. delete(PersistentClass)
- 1.1. createStatement( )
- 1.2. executeUpdate(string)
- execute SQL
- statement

## Slide 49

- Incorporating JDBC
- 49
- java.sql
- ResultSet
- (from java.sql)
- Connection
- (from java.sql)
- Statement
- (from java.sql)
- DriverManager
- (from java.sql)
- Sample Persistency Client Package