# Lesson13-ClassDesign


## Slide 1

- Phân tích thiết kế hệ thống
- Thiết kế lớp

## Slide 2

- Nội dung
- Tạo các lớp thiết kế ban đầu
- Xác định các hoạt động
- Xác định các phương thức
- Xác định các trạng thái
- Xác định các thuộc tính
- Xác định các phụ thuộc
- Xác định các liên kết
- Xác định sự tổng quát hóa
- Giải quyết xung đột usecase
- Đáp ứng các đòi hỏi phi chức năng
- 2

## Slide 3

- Thiết kế lớp
- 3
- Supplementary
- Specifications
- ClassDesign
- Project SpecificGuidelines
- Design Classes

## Slide 4

- Các bước thiết kế lớp
- Tạo các lớp thiết kế ban đầu
- Xác định các hoạt động
- Xác định các phương thức
- Xác định các trạng thái
- Xác định các thuộc tính
- Xác định các phụ thuộc
- Xác định các liên kết
- Xác định sự tổng quát hóa
- Giải quyết các xung đột usecase
- Đáp ứng các đòi hỏi phi chức năng
- 4

> **Ghi chú giảng viên:** At this point, we create one or several (initial) design classes from the original design classes given as input to this activity. The design classes created in this step will be refined, adjusted, split and/or merged in the subsequent steps when assigned various "design" properties, such as operations, methods, and a state machine, describing how the class is designed.

## Slide 5

- Cân nhắc lớp thiết kế
- Các dạng lớp
  - Lớp biên
  - Lớp thực thể
  - Lớp điều khiển
- Các mẫu thiết kế
- Các cơ chế kiến trúc
  - Cơ chế lưu trữ
  - Cơ chế phân tán
  - etc.
- 5

> **Ghi chú giảng viên:** When performing Class Design, you need to consider:
How the classes that were identified in analysis as boundary, control, and entity classes will be realized in the implementation.
How design patterns can be used to help solve implementation issues.
How the architectural mechanisms will be realized in terms of the defined design classes.
Specific strategies can be used to design a class, depending on its original analysis stereotype (boundary, control, and entity).  These stereotypes are most useful during Use-Case Analysis when identifying classes and allocating responsibility.  At this point in design, you really no longer need to make the distinction — the purpose of the distinction was to get you to think about the roles objects play, and make sure that you separate behavior according to the forces that cause objects to change.  Once you have considered these forces and have a good class decomposition, the distinction is no longer really useful.
Here the class is refined to incorporate the architectural mechanisms.
When you identify a new class, make an initial pass at its relationships.  These are just the initial associations that tie the new classes into the existing class structure.  These will be refined throughout Class Design.

## Slide 6

- Một lớp nên có một mục đích đơn, rõ ràng. Lớp nên làm 1 việc và làm tốt việc đó.
- Bao nhiêu lớp thì đủ?
- Nhiều, các lớp sẽ đơn giản và
  - Đóng gói ít nghiệp vụ hệ thống
  - Khả năng sử dụng lại cao
  - Dễ thể hiện
- Ít, các lớp sẽ phức tạp và
  - Đóng gói nhiều nghiệp vụ hệ thống
  - Ít khả năng sử dụng lại
  - Khó thể hiện
- 6

> **Ghi chú giảng viên:** These are some things you should think about as you define additional classes.
The proper size of a class depends heavily on the implementation environment. Classes should map directly to some phenomenon in the implementation language in such a way that the mapping results in good code.
With that said, you should design as if you had classes and encapsulation even if your implementation language does not support it. This will help keep the structure easy to understand and modify.

## Slide 7

- Các chiến lược thiết kế lớp biên
- Các lớp biên giao diện người dùng (UI)
  - Công cụ thiết kế giao diện nào sẽ được dùng?
  - Bao nhiêu giao diện sẽ được tạo bởi công cụ?
- Các lớp biên giao diện hệ thống ngoài
  - Thường được mô hình như 1 hệ thống con
- MainForm
- SubWindow
- DropDownList
- Button
- MainWindow
- 7

> **Ghi chú giảng viên:** During Analysis, high-level boundary classes are identified. During Design, the design must be completed. You may need to create additional classes to support actual GUI and external system interactions.
Some mechanisms used to implement the UI can be architecturally significant. These should be identified and described by the architect in the Identify Design Mechanisms activity, and applied by the designer here in the Class Design activity. Design of user interface boundary classes will depend on the user interface development tools being used on the project. You only need design what the development environment will not automatically create for you. All GUI builders are different. Some create objects containing the information from the window. Others create data structures with the information. Any prototyping of the user interface done earlier is a good starting point for this phase of design.
Since interfaces to external systems usually have complex internal behavior, they are typically modeled as subsystems. If the interface is less complex, such as a pass through to an existing API, you may represent it with one or more design classes. In the latter case, use a single design class per protocol, interface, or API.

## Slide 8

- Các chiến lược thiết kế lớp thực thể
- Các đối tượng thực thể thường là đối tượng bị động và được lưu trữ
- Các yêu cầu về hiệu năng có thể đòi hỏi phân rã
- Analysis
- FatClassLazyDataHelper
- - rarelyUsedAttr1
- - rarelyUsedAttr2
- Design
- FatClass
- - privateAttr
- + getCommonlyUsedAttr1()
- + getCommonlyUsedAttr2()
- + getRarelyUsedAtt1()
- + getRarelyUsedAtt2()
- FatClassDataHelper
- - commonlyUsedAttr1
- - commonlyUsedAttr2
- 1
- 0..1
- FatClass
- - privateAttr
- - commonlyUsedAttr1
- - commonlyUsedAttr2
- - rarelyUsed1
- - rarelyUsed2
- << Entity >>
- 8

> **Ghi chú giảng viên:** During Analysis, entity classes may have been identified and associated with the analysis mechanism for persistence, representing manipulated units of information. Performance considerations may force some re-factoring of persistent classes, causing changes to the Design Model that are discussed jointly between the database designer and the designer responsible for the class. The details of a database-based persistence mechanism are designed during Database Design, which is beyond the scope of this course. 
Here we have a persistent class with five attributes. One attribute is not really persistent; it is used at runtime for bookkeeping. From examining the use cases, we know that two of the attributes are used frequently.  Two other attributes are used less frequently. During Design, we decide that we’d like to retrieve the commonly used attributes right away, but retrieve the rarely used ones only if some client asks for them.  We do not want to make a complex design for the client, so, from a data standpoint, we will consider the FatClass to be a proxy in front of two real persistent data classes.  It will retrieve the FatClassDataHelper from the database when it is first retrieved. It will only retrieve the FatClassLazyDataHelper from the database in the rare occasion that a client asks for one of the rarely used attributes.
Such behind-the-scenes implementation is an important part of tuning the system from a data-oriented perspective while retaining a logical object-oriented view for clients to use.

## Slide 9

- Các chiến lược thiết kế lớp điều khiển
- Điều gì xảy ra với các lớp điều khiển?
  - Chúng có thực sự cần thiết?
  - Có nên chia nhỏ chúng ra không?
- Quyết định dựa vào đâu?
  - Độ phức tạp
  - Khả năng thay đổi
  - Sự phân tán và hiệu năng
  - Quản lý giao dịch
- 9

> **Ghi chú giảng viên:** If control classes seem to be just “pass-throughs” from the boundary classes to the entity classes, they may be eliminated.  
Control classes may become true design classes for any of the following reasons:
They encapsulate significant control flow behavior. 
The behavior they encapsulate is likely to change.
The behavior must be distributed across multiple processes and/or processors.
The behavior they encapsulate requires some transaction management.
We saw in the Describe Distribution module how a single control class in Analysis became two classes in Design (a proxy and a remote).  For our example, the control classes were needed in Design.

## Slide 10

- Các bước thiết kế lớp
- Tạo các lớp thiết kế ban đầu
- Xác định các hoạt động
- Xác định các phương thức
- Xác định các trạng thái
- Xác định các thuộc tính
- Xác định các phụ thuộc
- Xác định các liên kết
- Xác định sự tổng quát hóa
- Giải quyết các xung đột usecase
- Đáp ứng các yêu cầu phi chức năng
- 10

![Slide 10 - Hình 1](images/Lesson13-ClassDesign/slide_10_img_1.png)

> **Ghi chú giảng viên:** At this point, an initial set of design classes has been identified.  Now we can turn our attention to finalizing the responsibilities that have been allocated to those classes.

## Slide 11

- Các thông báo được trình bày trong biểu đồ tương tác
- Chức năng phụ thuộc thể hiện khác
  - Các chức năng quản lý
  - Yêu cầu copy lớp
  - Yêu cầu kiểm định chất lượng
- Các hoạt động: Tìm ra chúng từ đâu?
- : ClassA
- 1 : V/Perform Responsibility\
- : ClassB
- : ClassA
- 1 : \performResponsibility (): result\
- : ClassB
- 11

> **Ghi chú giảng viên:** To identify operations on design classes: 
Study the responsibilities of each corresponding analysis class, creating an operation for each responsibility. Use the description of the responsibility as the initial description of the operation. 
Study the Use-Case Realizations in the class participations to see how the operations are used by the Use-Case Realizations. Extend the operations, one Use-Case Realization at a time, refining the operations, their descriptions, return types and parameters. Each Use-Case Realization's requirements, as regards classes, are textually described in the Flow of Events of the Use-Case Realization. 
Study the use-case Special Requirements, to make sure that you do not miss implicit requirements on the operation that might be stated there. 
Use-Case Realizations cannot provide enough information to identify all operations. To find the remaining operations, consider the following: 
Is there a way to initialize a new instance of the class, including connecting it to instances of other classes to which it is associated? 
Is there a need to test to see if two instances of the class are equivalent? 
Is there a need to create a copy of a class instance? 
Are any operations required on the class by mechanisms which they use? (Example: a “garbage collection” mechanism may require that an object be able to drop all of its references to all other objects in order for unused resources to be freed.)

## Slide 12

- Tên và mô tả các hoạt động
- Đặt tên hoạt động phù hợp
  - Báo hiệu đầu ra
  - Nhìn từ góc độ người dùng
  - Nhất quán giữa các lớp
- Xác định cấu trúc hoạt động
  - operationName([direction]parameter : class,..) : returnType
    - Direction là in, out hoặc inout với mặt định là in
- Cung cấp mô tả ngắn, ý nghĩa của tất cả các tham số
- 12

> **Ghi chú giảng viên:** Operations should be named to indicate their outcome. For example, getBalance() versus calculateBalance(). One approach for naming operations that get and set properties is to simply name the operation the same name as the property.  If there is a parameter, it sets the property; if not, it returns the current value.
You should name operations from the perspective of the client asking for a service to be performed by the class. For example, getBalance() versus receiveBalance(). The same applies to the operation descriptions. Descriptions should always be written from the operation USER’s perspective. What service does the operation provide? 
It is best to specify the operations and their parameters using implementation language syntax and semantics. This way the interfaces will already be specified in terms of the implementation language when coding starts.

## Slide 13

- Hướng dẫn: thiết kế hoạt động
- Cân nhắc các tham số:
  - Tham trị hay tham biến
  - Có bị biến đổi bởi hoạt động
  - Là lựa chọn hay bắt buộc
  - Các giá trị mặc định
  - Miền giá trị
- Càng ít tham số càng tốt
- Truyền đối tượng thay vì cấu trúc “data bits”
- 13

> **Ghi chú giảng viên:** In addition to the short description of the parameter, be sure to include things like:
Whether the parameter should be passed by value or by reference, and if by reference, is the parameter changed by the operation? By value means that the actual object is passed. By reference means that a pointer or reference to the object is passed.The signature of the operation defines the interface to objects of that class, and the parameters should therefore be designed to promote and define what that interface is. For example, if a parameter should never be changed by the operation, then design it so that it is not possible to change it — if the implementation environment supports that type of design.
Whether parameters may be optional and/or have default values when no value is provided.
Whether the parameter has ranges of valid values. 
The fewer parameters you have, the better. Fewer parameters help to promote understandability, as well as maintainability. The more parameters clients need to understand, the more tightly coupled the objects are likely to be conceptually.
One of the strengths of OO is that you can manipulate very rich data structures, complete with associated behavior. Rather than pass around individual data fields (for example, StudentID), strive to pass around the actual object (for example, Student).  Then the recipient has access to all the properties and behavior of that object.

## Slide 14

- Public operations
- Protected
- operations
- Private
- operations
- Tính nhìn thấy của hoạt động
- Tính nhìn thấy tạo nên tính đóng gói
- Có thể là public, protected, hay private
- 14

> **Ghi chú giảng viên:** Operation visibility is the realization of the key object-orientation principle of encapsulation.
Public members are accessible directly by any client.
Protected members are directly accessible only by instances of subclasses.
Private members are directly accessible only by instances of the class to which they are defined.
How do you decide what visibility to use? Look at the Interaction diagrams on which the operation is referenced.  If the message is from outside of the object, use public. If it is from a subclass, use protected.  If it’s from itself, use private. You should define the most restrictive visibility possible that will still accomplish the objectives of the class. Client access should be granted explicitly by the class and not taken forcibly.
Visibility applies to attributes as well as operations. Attributes are discussed later in this module.

## Slide 15

- Mô tả tính nhìn thấy?
- Sử dụng các ký hiệu sau:
  - +	Public access
  - #	Protected access
  - -	Private access
- Class1
- - privateAttribute
- + publicAttribute
- # protectedAttribute
- - privateOperation ()
- + publicOPeration ()
- # protecteOperation ()

> **Ghi chú giảng viên:** In the UML, you can specify the access clients have to attributes and operations.
Export control is specified for attributes and operations by preceding the name of the member with the following symbols:  
   +  Public
   #  Protected
   -  Private

## Slide 16

- Phạm vi
- Xác định số thể hiện của thuộc tính/hoạt động
  - Thể hiện (Instance): một thể hiện cho mỗi thể hiện lớp
  - Lớp (Classifier): một thể hiện cho tất cả các thể hiện của lớp
- Phạm vi lớp được chú giải bằng cách gạch chân.
- Class1
- - classifierScopeAttr
- - instanceScopeAttr
- + classifierScopeOp ()
- + instanceScopeOp ()
- 16

> **Ghi chú giảng viên:** The owner scope of an attribute/operation determines whether or not the attribute/operation appears in each instance of the class (instance scoped), or if there is only one instance for all instances of the class (classifier scoped).
Classifier-scoped attributes and operations are denoted by underlining their names.  Lack of an underline indicates instance-scoped attributes and operations.
Classifier-scoped attributes are shared among all instances of the classifier type.
In most cases, attributes and operations are instance scoped.  However, if there is a need to have a single instance of an operation, say to generate a unique ID among class instances, or to create a class instance, the classifier scope operations can be used.  
Classifier-scoped operations can only access classifier-scoped attributes.

## Slide 17

- Thí dụ: Phạm vi
- Student
- - name
- - address
- - nextAvailID : int
- + addSchedule ([in] theSchedule : Schedule, [in] forSemester : Semester)
- + getSchedule ([in] forSemester : Semester) : Schedule
- + hasPrerequisites ([in] forCourseOffering : CourseOffering) : boolean
- # passed ([in] theCourseOffering : CourseOffering) : boolean
- + getNextAvailID () : int
- <<Entity>>
- - studentID
- 17

> **Ghi chú giảng viên:** In the above example, there is a single classifier-scoped attribute, nextAvailID, and a single classifier-scoped operation, getNextAvailID().  These classifier-scoped class features support the generation of a unique ID for each Student.  
Each Student instance has its own unique StudentID, whereas, there is only one nextAvailID for all Student instances.
The getNextAvailID() classifier-scoped operation can only access the classifier scope attribute nextAvailID.

## Slide 18

- Thí dụ: Xác định các hoạt động
- CourseOffering
- <<Entity>>
- Student
- + getTuition() : double
- + addSchedule ( [in] aSchedule : Schedule)
- + getSchedule ( [in] forSemester : Semester) : Schedule
- + deleteSchedule ( [in] forSemester : Semester)
- + hasPrerequisites ( [in] forCourseOffering : CourseOffering) : boolean
- # hasPassed ( [in] aCourseOffering : CourseOffering) : boolean
- + getNextAvailID() : int
- + getStudentID() : int
- + getName() : String
- + getAddress() : String
- <<Entity>>
- RegistrationController
- + submitSchedule()
- + saveSchedule()
- + getCourseOfferings() : CourseOfferingList
- + getCurrentSchedule ( [in] forStudent : Student, [in] forSemester : Semester) : Schedule
- + deleteCurrentSchedule()
- + new ( [in] forStudentID : String)
- + getStudent ( [in] anID : int) : Student
- <<control>>
- Schedule
- <<Entity>>
- 0..1
- 0..1
- + registrant
- 0..*
- 1
- 0..1
- 0..1
- +currentSchedule
- 0..*
- 0..*
- +primaryCourses
- 0..4
- +alternateCourses
- 0..2
- ICourseCatalogSystem
- + getCourseOfferings()
- + initialize()
- <<Interface>>
- 1
- 0..*
- 18

> **Ghi chú giảng viên:** This example is a portion of the VOPC for the Register for Courses Use-Case Realization. 
Notice the <<class>> operations.
Those operations marked with a ‘+’ are public and can be invoked by clients of the class.
Those operations marked with a # are protected and can only be invoked by the defining class and any subclasses. These operations usually correspond to reflexive operations on the interaction diagrams.
The dependency from the Student class to the CourseOfferingClass was added to support the inclusion of the CourseOffering as a parameter to operations within the Student class.
Semester is included as the type for several parameters in the Student operations. For the Course Registration System, it is considered to be an abstract data type that has no significant behavior and thus is not modeled as a separate class.
Note: The attribute compartment has been suppressed in the above diagram.

## Slide 19

- Các bước thiết kế lớp
- Tạo các lớp thiết kế ban đầu
- Xác định các hoạt động
- Xác định các phương thức
- Xác định các trạng thái
- Xác định các thuộc tính
- Xác định các phụ thuộc
- Xác định các liên kết
- Xác định sự tổng quát hóa
- Giải quyết các xung đột usecase
- Đáp ứng các yêu cầu phi chức năng
- 19

> **Ghi chú giảng viên:** Once the operations have been defined, some additional information may need to be documented for the class implementers.

## Slide 20

- Các định các phương thức
- Phương thức là gì?
  - Mô tả thể hiện của hoạt động
- Mục đích
  - Xác định các khía cạnh thể hiện đặc biệt của hoạt động
- Các nội dung cần cân nhắc:
  - Giải thuật đặc biệt
  - Sử dụng các đối tượng, hoạt động khác
  - Cách các thuộc tính và tham số được thể hiện và sử dụng
  - Cách các quan hệ được thể hiện và sử dụng
- 20

> **Ghi chú giảng viên:** A method specifies the implementation of an operation. It describes how the operation works, not just what it does.
The method, if described, should discuss: 
How operations are to be implemented. 
How attributes are to be implemented and used to implement operations. 
How relationships are to be implemented and used to implement operations. 
The requirements will naturally vary from case to case. However, the method specifications for a class should always state: 
What is to be done according to the requirements. 
What other objects and operations are to be used.
More specific requirements may concern: 
How parameters are to be implemented. 
Any special algorithms to be used.
In many cases, where the behavior required by the operation is sufficiently defined by the operation name, description and parameters, the methods are implemented directly in the programming language. Where the implementation of an operation requires use of a specific algorithm, or requires more information than is presented in the operation's description, a separate method description is required.

## Slide 21

- Các bước thiết kế lớp
- Tạo các lớp thiết kế ban đầu
- Xác định các hoạt động
- Xác định các phương thức
- Xác định các trạng thái
- Xác định các thuộc tính
- Xác định các phụ thuộc
- Xác định các liên kết
- Xác định sự tổng quát hóa
- Giải quyết các xung đột usecase
- Đáp ứng các yêu cầu phi chức năng
- 21

> **Ghi chú giảng viên:** Now that we have a pretty clear understanding of the functionality provided by each of the classes, we can determine which of these classes have significant state behavior and model that behavior.
Note: Statechart diagrams are specific to a class and are important during detailed design, so they are presented here in Class Design. However, statecharts may be developed at any point in the software development lifecycle.

## Slide 22

- Xác định các trạng thái
- Mục đích
  - Thiết kế cách trạng thái của đối tượng ảnh hưởng hành vi của nó
  - Phát triển biểu đồ trạng thái để mô hình hành vi này
- Các nội dung cần cân nhắc :
  - Các đối tượng nào có trạng thái có nghĩa?
  - Xác định các trạng thái có thể của đối tượng thế nào?
  - Biểu đồ trạng thái trong tổng thể mô hình thế nào?
- 22

> **Ghi chú giảng viên:** The state an object resides in is a computational state, and is defined by the stimuli the object can receive and what operations can be performed as a result.  An object that can reside in many computational states is state-controlled.
For each class exhibiting state-controlled behavior, describe the relations between an object’s states and an object’s operations.

## Slide 23

- Biểu đồ chuyển đổi trạng thái?
- Đồ thị có hướng của các trạng thái (nodes) được kết nối bởi các đường chuyển đổi (directed arcs)
- Mô tả lịch sử của đối tượng phản ứng
- State
- State
- Transition
- Guard Condition
- Action
- Event
- State1
- State2
- Event(args)[guard condition]/action
- 23

> **Ghi chú giảng viên:** A statechart is a tool for describing: 
States the object can assume.
Events that cause an object to transition from state to state.
Significant activities and actions that occur as a result.
A statechart is a diagram used to show the life history of a given class, the events that cause a transition from one state to another, and the actions that result from a state change. Statecharts emphasize the event-ordered behavior of a class instance.
The state space of a given class is the enumeration of all the possible states of an object.
A state is a condition in the life of an object. The state of an object determines its response to different events.
An event is a specific occurrence (in time and space) of a stimulus that can trigger a state transition. 
A transition is a change from an originating state to a successor state as a result of some stimulus. The successor state could possibly be the originating state. A transition may take place in response to an event, and can be labeled with an event.
A guard condition is a Boolean expression of attribute values that allows a transition only if the condition is true.
An action is an atomic execution that results in a change in state, or the return of a value.
An activity is a non-atomic execution within a state machine.

## Slide 24

- Các trạng thái đặc biệt
- Trạng thái khởi đầu
  - Trạng thái khi đối tượng được tạo ra
  - Bắt buộc
  - Chỉ có 1 trạng thái khởi đầu
- Trạng thái kết thúc
  - Chỉ báo điểm kết thúc của đối tượng
  - Là lựa chọn
  - Có thể có nhiều trạng thái kết thúc
- State1
- State2
- 24

> **Ghi chú giảng viên:** The initial state is the state entered when an object is created
An initial state is mandatory.
Only one initial state is permitted. 
The initial state is represented as a solid circle.
A final state indicates the end of life for an object 
A final state is optional.
More than one final state may exist.
A final state is indicated by a bull’s eye.

## Slide 25

- Các thuộc tính động và có ý nghĩa
- Sự tồn tại hay không tồn tại của 1 liên kết nào đó
- Nhận diện và xác định các trạng thái
- The maximum number of students per course offering is 10
- numStudents  <  10
- numStudents  > =  10
- Link to Professor
- Exists
- Link to Professor
- Doesn’t Exist
- Professor
- << Entity >>
- CourseOffering
- << Entity >>
- Open
- Closed
- 0..*
- 0..1
- Assigned
- Unassigned
- 25

> **Ghi chú giảng viên:** The states of an object can be found by looking at its class’ attributes and relationships with other classes.
Do not forget to establish the initial and final states for the object. If there are pre-conditions or post-conditions of the initial and final states, define those as well. 
It is important not only to identify the different states, but also to explicitly define what it means to be in a particular state.
The above example demonstrates two states of a CourseOffering class instance.  A CourseOffering instance may have a Professor assigned to teach it or not (hence the multiplicity of 0..1 on the Professor end of the CourseOffering-Professor association). If a Professor has been assigned to the CourseOffering instance, the state of the CourseOffering instance is “Assigned.”  If a Professor has not been assigned to the CourseOffering instance, the state of the CourseOffering instance is “Unassigned.”

## Slide 26

- Xem xét các hoạt động giao diện của lớp
- Events: addProfessor, removeProfessor
- Nhận diện các sự kiện
- CourseOffering
- << Entity >>
- + addProfessor()
- + removeProfessor()
- 0..*
- 0..1
- Professor
- << Entity >>
- 26

> **Ghi chú giảng viên:** Determine the events to which the object responds. These can be found in the object's interfaces or protocols. 
The class must respond to all messages coming into the class instances on all of the interaction diagrams. These messages should correspond to operations on the associated classes. Thus, looking at the class interface operations provides an excellent source for the events the class instance must respond to.
In the above example, two of the CourseOffering operations are addProfessor() and removeProfessor. Each of these operations can be considered an event that a CourseOffering instance must respond to.
Note: A subset of the CourseOffering behavior is shown above.
Events are not operations, although they often map 1 to 1.  Remember: Events and operations are not the same thing.

## Slide 27

- Nhận diện các chuyển đổi
- Với mỗi trạng thái, xác định các sự kiện gây ra sự chuyển đổi, xem xét cả các điều kiện
- Các chuyển đổi mô tả đáp ứng xảy ra khi đối tượng nhận sự kiện
- CourseOffering
- << Entity >>
- + addProfessor()
- + removeProfessor()
- 0..*
- 0..1
- Professor
- << Entity >>
- Assigned
- Unassigned
- removeProfessor
- addProfessor
- 27

> **Ghi chú giảng viên:** From the initial state to the final state, lay out the top-level states the object may be in. Connect these states with transitions triggered by the appropriate events. Continue by adding these transitions.
If there are multiple automatic transitions, each transition needs a guard condition. The conditions must be mutually exclusive.
Each state transition event can be associated with an operation.  Depending on the object's state, the operation may have a different behavior. The transition events describe how this occurs.
In the above example, when a CourseOffering instance is Unassigned (meaning a Professor has not been assigned to teach it yet), and the instance receives an addProfessor event, the CourseOffering instance transitions into the Assigned state.  Conversely, when a CourseOffering instance is Assigned (meaning a Professor has been assigned to teach it), and the instance receives a “removeProfessor” event, the CourseOffering instance transitions into the Unassigned state.
Note: A subset of the CourseOffering behavior is shown above.

## Slide 28

- StateC
- Exit/someAction
- StateB
- Do/anActivity
- StateA
- Bổ sung các hoạt động, hành động
- Hoạt động
  - Liên kết với trạng thái
  - Thực hiện trong trạng thái
  - Có thể tốn thời gian để thực hiện
  - Có thể cắt ngang
- Hành động
  - Liên kết với 1 chuyển đổi
  - Thực hiện nhanh
  - Không thể cắt ngang
- Action
- Activity
- Entry/anAction
- Event[condition]/action
- 28

> **Ghi chú giảng viên:** An activity is:
A non-atomic execution within a state machine.
An operation that takes time to complete.  
Interruptible (that is, an event may be received during the activity, which may result in a state change). 
Activities are associated with a state. An activity starts as soon as the state is entered, and can run to completion or, as noted above, can be interrupted by an outgoing transition.
Sometimes, the sole purpose of a state is to perform an activity.  An automatic transition occurs when the activity is complete.
An action is: 
An atomic execution that results in a change in state, or the return of a value.  
An operation that is associated with a transition.  
Actions conceptually take an insignificant amount of time to complete, and are considered non-interruptible. Action names are shown on the transition arrow preceded by a slash.
When an action must occur no matter how a state is entered or exited, the action can be associated with the state.  In reality, the action is associated with every transition entering or exiting the state.  The action is shown inside the state icon preceded by the keyword “entry” or “exit.”

## Slide 29

- Thí dụ: Biểu đồ chuyển đổi trạng thái
- addStudent / numStudents = numStudents + 1
- Unassigned
- Assigned
- Full
- Canceled
- do: Send cancellation notices
- Committed
- do: Generate class roster
- closeRegistration [ has Professor assigned ]
- close
- / numStudents = 0
- addProfessor
- closeRegistration
- removeStudent [numStudents >0]/ numStudents = numStudents - 1
- cancel
- removeProfessor
- [ numStudents = 10 ]
- close[ numStudents < 3 ]
- closeRegistration[ numStudents >= 3 ]
- close[ numStudents >= 3 ]
- addStudent /
- numStudents = numStudents + 1
- cancel
- removeStudent[ numStudents > 0] / numStudents = numStudents - 1
- close
- [ numStudents = 10 ]
- cancel
- 29

> **Ghi chú giảng viên:** The above is a statechart for the CourseOffering class. Here are some things to note about it:
A student can be added or removed from the course offering when the course offering is in the assigned or unassigned state.
The closing of a course occurs in two phases: 
Close registration is where course offerings are committed if they have a professor and enough students or canceled if there is no professor. At this point, the course offering is not closed due to low enrollment because during schedule leveling, students may be added or removed from the course offering. Leveling is where it is verified that the maximum number of selected course offerings have been committed by selecting alternates, where necessary.
Close is where the final status of a course offering is determined. If there is a professor and there are enough students, the course offering is committed. If not, the course offering is canceled. This is meant to occur after leveling.

## Slide 30

- Thí dụ: Biểu đồ chuyển đổi trạng thái với các trạng thái lồng và lịch sử
- superstate
- substate
- addStudent /
- numStudents = numStudents + 1
- Open
- Unassigned
- Assigned
- H
- add a professor
- Closed
- Canceled
- do: Send cancellation notices
- Full
- Committed
- do: Generate class roster
- closeRegistration
- close
- remove a professor
- close[ numStudents < 3 ]
- [ numStudents = 10 ]
- closeRegistration[ numStudents >= 3 ]
- close[ numStudents >= 3 ]
- closeRegistration [ has Professor assigned ]
- close
- / numStudents = 0
- removeStudent[ numStudents > 0] / numStudents = numStudents - 1
- cancel
- cancel
- 30

> **Ghi chú giảng viên:** Statecharts can become unmanageably large and complex.  Nested states may be used to simplify complex diagrams.  A superstate is a state that encloses nested states called substates.  Common transitions of the substates are represented at the level of the superstate.  Any number of levels of nesting is permitted. 
The history indicator supports the modeling of “memorized” states.  A history indicator (circled H) is placed in the state region whose last executed state needs to be “remembered” after an activity has been interrupted.  The use of the history feature indicates that upon return to a superstate, the most recently visited substate will be entered. 
The history indicator is a “pseudo-state,” similar to the stop state.  States that make use of history must have their transition arrows going to the history pseudo-state.  Transitions to the history indicator cause the last state that was executed in the enclosing state region to be resumed.  Transitions to the outer boundary of the state region cause a transition back to the start state of the region.  If the history feature is not used, the initial substate will always be entered when the superstate is entered.
The above is the CourseOffering class statechart where nested states with history have been used to simplify the diagram.  The Open superstate was created to leverage the common transitions of the Unassigned and Assigned states.  The use of the history indicator demonstrates that when the common transitions occur, the CourseOffering returns to the substate that it was in when the event was received.

## Slide 31

- Các đối tượng nào có các trạng thái có nghĩa?
- Các đối tượng mà vai trò của nó được làm rõ bởi các chuyển đổi trạng thái
- Các trường hợp sử dụng phức tạp được điều khiển bởi trạng thái
- Không cần thiết khi mô hình các đối tượng như:
  - Các đối tượng ánh xạ trực tiếp vào thể hiện
  - Các đối tượng không được điểu khiển bởi trạng thái
  - Các đối tượng với chỉ một trạng thái tính toán
- 31

> **Ghi chú giảng viên:** The state an object resides in is a computational state. It is defined by the stimuli the object can receive and what operations can be performed as a result.  An object that can reside in many computational states is state-controlled.
The complexity of an object depends on:
The number of different states.
The number of different events it reacts to.
The number of different actions it performs that depend on its state.
The degree of interaction with its environment (other objects).
The complexity of conditional, repetitive transitions.

## Slide 32

- Các sự kiện có thể ánh xạ tới các hoạt động
- Các phương thức nên được cập nhật với các thông tin trạng thái xác định
- Các trạng thái thường được thể hiện bởi các thuộc tính
  - Điều này tạo đầu vào cho bước “Xác định thuộc tính”
- (Stay tuned for derived attributes)
- Biểu đồ trạng thái và các biểu đồ khác?
- Open
- CourseOffering
- << Entity >>
- - numStudents
- + addStudent()
- Full
- [numStudents=10]
- addStudent / numStudents = numStudents + 1
- 32

> **Ghi chú giảng viên:** Some state transition events can be associated with an operation. Depending on the object's state, the operation may have a different behavior. The transition events describe how this occurs.
The method description for the associated operation should be updated with the state-specific information, indicating what the operation should do for each relevant state. 
Operation calls are not the only source of events. In the UML, you can model four different kinds of events: 
Signals
Calls
Passing of time
Change in state
States are often represented using attributes.The state charts serve as input into the attribute identification step.

## Slide 33

- Các bước thiết kế lớp
- Tạo các lớp thiết kế ban đầu
- Xác định các hoạt động
- Xác định các phương thức
- Xác định các trạng thái
- Xác định các thuộc tính
- Xác định các phụ thuộc
- Xác định các liên kết
- Xác định sự tổng quát hóa
- Giải quyết các xung đột usecase
- Đáp ứng các yêu cầu phi chức năng
- 33

![Slide 33 - Hình 1](images/Lesson13-ClassDesign/slide_33_img_1.png)

> **Ghi chú giảng viên:** At this point, we have a pretty good understanding of the design classes, their functionality, and their states.  All of this information affects what attributes are defined.

## Slide 34

- Các thuộc tính: Cách tìm chúng?
- Xem xét các mô tả phương thức
- Xem xét các trạng thái
- Xem xét các thông tin mà lớp cần duy trì
- 34

> **Ghi chú giảng viên:** Attributes the class needs to carry out its operations and the states of the class are identified during the definition of methods. Attributes provide information storage for the class instance and are often used to represent the state of the class instance. Any information the class itself maintains is done through its attributes. 
You may need to add additional attributes to support the implementation and establish any new relationships that the attributes require.
Check to make sure all attributes are needed. Attributes should be justified — it is easy for attributes to be added early in the process and survive long after they are no longer needed due to shortsightedness. Extra attributes, multiplied by thousands or millions of instances, can have a large effect on the performance and storage requirements of the system.

## Slide 35

- Thể hiện thuộc tính
- Xác định tên, kiểu, giá trị mặc định
  - attributeName : Type = Default
- Tuân thủ quy tắc đặt tên của ngôn ngữ thể hiện
- Kiểu nên là kiểu dữ liệu cơ bản của ngôn ngữ thể hiện
  - Built-in data type, user-defined data type, or user-defined class
- Xác định thuộc tính truy cập
  - Public: +
  - Private: -
  - Protected: #
- 35

> **Ghi chú giảng viên:** In analysis, it was sufficient to specify the attribute name only, unless the representation was a requirement that was to constrain the designer.
During Design, for each attribute, define the following: 
Its name, which should follow the naming conventions of both the implementation language and the project. 
Its type, which will be an elementary data type supported by the implementation language. 
Its default or initial value, to which it is initialized when new instances of the class are created. 
Its visibility, which will take one of the following values: 
Public: The attribute is visible both inside and outside the package containing the class. 
Protected: The attribute is visible only to the class itself, to its subclasses, or to friends of the class (language dependent) 
Private: The attribute is visible only to the class itself and to friends of the class. 
For persistent classes, also include whether the attribute is persistent (the default) or transient. Even though the class itself may be persistent, not all attributes of the class need to be persistent.

## Slide 36

- Các thuộc tính dẫn xuất
- Thuộc tính dẫn xuất là gì?
  - Thuộc tính mà giá trị của nó có thể được tính toán dựa trên giá trị của các thuộc tính khác
- Khi nào sử dụng nó?
  - Khi không có đủ thời gian để tính lại mọi lần cần dùng tới nó
  - Khi thỏa hiệp giữa thời gian chạy và yêu cầu bộ nhớ
- 36

![Slide 36 - Hình 1](images/Lesson13-ClassDesign/slide_36_img_1.png)

> **Ghi chú giảng viên:** Derived attributes and operations indicate a constraint between values. They can be used to describe a dependency between attribute values that must be maintained by the class.  They do not necessarily mean that the attribute value is always calculated from the other attributes.

## Slide 37

- Thí dụ: Xác định thuộc tính
- RegistrationController
- << Control >>
- 0..1
- Student
- << Entity >>
- name
- address
- nextAvailID : int
- studentID : int
- dateOfBirth : Date
- ICourseCatalogSystem
- << interface >>
- Schedule
- << Entity >>
- CourseOffering
- << Entity >>
- number : String = “100”
- startTime : Time
- endTime : Time
- day : String
- /numStudents : int = ()
- - semester : Semester
- 0..1
- 0..1
- 0..1
- + registrant
- + currentSchedule
- 0..*
- 0..4
- 0..2
- 0..*
- + alternateCourses
- 1
- 0..*
- + primaryCourses
- 37

> **Ghi chú giảng viên:** The above example is a portion of the VOPC for the Register for Courses Use-Case Realization. It is the same diagram that was provided earlier in the Define Operations section, except now the operation compartment has been suppressed.
Notice the <<class >> attribute.
In this example, all attributes are private (marked with a “-”) to support encapsulation.  
The number of students currently enrolled in the CourseOffering is represented by the derived attribute, numStudents, which has a default value of 0.
Semester, Time, and Date are included as the type for some of the attributes.  For the Course Registration System, they are considered to be abstract data types that have no significant behavior and thus are not modeled as separate classes.

## Slide 38

- Các bước thiết kế lớp
- Tạo các lớp thiết kế ban đầu
- Xác định các hoạt động
- Xác định các phương thức
- Xác định các trạng thái
- Xác định các thuộc tính
- Xác định các phụ thuộc
- Xác định các liên kết
- Xác định sự tổng quát hóa
- Giải quyết các xung đột usecase
- Đáp ứng các yêu cầu phi chức năng
- 38

> **Ghi chú giảng viên:** Prior to Design, many of the relationships were modeled as associations.  Now, with the added knowledge you have gained throughout Design, you are in a position to refine some of those relationships into dependencies.

## Slide 39

- Phụ thuộc là gì?
  - Quan hệ giữa 2 đối tượng
- Mục đích
  - Xác định khi quan hệ cấu trúc không đòi hỏi
- Cân nhắc:
  - Supplier được nhìn thấy bởi client thế nào
- Xác định sự phụ thuộc
- Supplier
- Client
- 39

> **Ghi chú giảng viên:** During Analysis, we assumed that all relationships were structural (associations or aggregations). In Design, we must decide what type of communication pathway is required.
A dependency relationship denotes a semantic relationship between model elements, where a change in the supplier may cause a change in the client.

## Slide 40

- Phụ thuộc và Liên kết
- Liên kết là quan hệ cấu trúc
- Phụ thuộc là quan hệ phi cấu trúc
- Để các đối tượng nhìn thấy nhau, chúng phải có
  - Local variable reference
  - Parameter reference
  - Global reference
  - Field reference
- Association
- Dependency
- Supplier2
- Client
- Supplier1
- 40

> **Ghi chú giảng viên:** There are four options for creating a communication pathway to a supplier object:
Global:  The supplier object is a global object.
Parameter:  The supplier object is a parameter to, or the return class of, an operation in the client object.
Local:  The supplier object is declared locally (that is, created temporarily during execution of an operation).
Field:  The supplier object is a data member in the client object.
A dependency is a type of communication pathway that is a transient type of relationship. These occur when the visibility is global, parameter, or local.
Look at each association relationship and determine whether it should remain an association or become a dependency.  Associations and aggregations are structural relationships (field visibility). Association relationships are realized by variables that exist in the data member section of the class definition.  Any other relationships (global, local, and parameter visibility) are dependency relationships.

## Slide 41

- Liên kết và phụ thuộc trong sự cộng tác
- Một thể hiện của liên kết là 1 đường nối
  - Tất cả các đường nối trở thành liên kết nếu nó không thể hiện tham số, biến toàn cục hay địa phương
  - Các quan hệ phụ thuộc ngữ cảnh
- Các phụ thuộc là các đường nối tạm thời:
  - Trong khoảng thời gian giới hạn
  - Quan hệ độc lập ngữ cảnh
  - Quan hệ tổng hợp
- A dependency is a secondary type of relationship in that it doesn't tell
- you much about the relationship.  For details you need to consult the
- collaborations.
- 41

> **Ghi chú giảng viên:** According to the UML 1.3 Specification, a link is an instance of an association.  Specifically, an association declares a connection (link) between instances of the associated classifiers (classes). A dependency relationship indicates that the implementation or functioning of one or more elements requires the presence of one or more other elements.  
Note that links modeled as parameter, global, or local are transient links. They exist only for a limited duration and in the specific context of the collaboration; in that sense, they are instances of the association role in the collaboration. However, the relationship in a class model (independent of context) should be, as stated above, a dependency.  In The UML Reference Manual, the definition of a transient link is: "It is possible to model all such links as associations, but then the conditions on the associations must be stated very broadly, and they lose much of their precision in constraining combinations of objects." In this situation, the modeling of a dependency is less important than the modeling of the relationship in the collaboration, because the dependency does not describe the relationship completely, only that it exists.
If you believe that a link in a collaboration is a transient link, it indicates that the context-independent relationship between the classes is a dependency. Dependency is a “summary” relationship — for details you have to consult the behavioral model.
Context is defined as "a view of a set of related modeling elements for a particular purpose."

## Slide 42

- Khả năng nhìn thấy biến địa phương
- Toán tử op1() chứa 1 biến địa phương của lớp ClassB
- Class Diagram
- Collaboration Diagram
- ClassA
- :ClassA
- + op1 ( )
- ClassB
- :ClassB
- L
- 42

> **Ghi chú giảng viên:** Is the receiver a temporary object created and destroyed during the operation itself? If so, establish a dependency between the sender and receiver classes in a class diagram containing the two classes. In addition, if the Collaboration diagram format for interactions is used, qualify the link visibility, setting it to “local.” 
The “L” on the link in the associated Collaboration diagram indicates that the supplier object is local to an operation of the client object.  This type of relationship would be modeled as a dependency if this local visibility link is the only type of link that exists between the two classes.

## Slide 43

- Khả năng nhìn thấy tham số
- Thể hiện của lớp ClassB được truyền tới thể hiện của lớp ClassA
- Class Diagram
- Collaboration Diagram
- ClassA
- :ClassA
- + op1 ( [in] aParam : ClassB )
- ClassB
- :ClassB
- P
- 43

> **Ghi chú giảng viên:** Is the reference to the receiver passed as a parameter to the operation? If so, establish a dependency between the sender and receiver classes in a Class diagram containing the two classes. In addition, if the Collaboration diagram format for interactions is used, qualify the link visibility, setting it to “parameter.” 
The “P” on the link in the associated collaboration diagram indicates that the supplier object is visible to the client object because it is a parameter for one of the client's operations.  This type of relationship would be modeled as a dependency if this parameter visibility link is the only type of link that exists between the two classes.

## Slide 44

- Khả năng nhìn thấy toàn cục
- Thể hiện của lớp ClassB được nhìn thấy bởi nó là toàn cục
- Class Diagram
- Collaboration Diagram
- ClassA
- :ClassA
- + op1 ( )
- ClassB
- :ClassB
- G
- + utilityOp ( )
- 44

> **Ghi chú giảng viên:** Is the receiver a “global?” If so, establish a dependency between the sender and receiver classes in a class diagram containing the two classes. In addition, if the Collaboration diagram format for interactions is used, qualify the link visibility, setting it to “global.”
The “G” on the link in the associated Collaboration diagram indicates that the supplier object is global to the client object.  This type of relationship would be modeled as a dependency if this parameter visibility link is the only type of link that exists between the two classes.

## Slide 45

- Quan hệ lâu dài — Liên kết (Nhìn thấy ở mức trường)
- Quan hệ tạm thời — Phụ thuộc
  - Nhiều đối tượng chia sẻ cùng 1 thể hiện
    - Truyền thể hiện như tham số (parameter visibility)
    - Tạo thể hiện như một đối tượng toàn cục (global visibility)
  - Các đối tượng không chia sẻ cùng 1 thể hiện (local visibility)
- Thời gian để tạo và hủy bỏ?
  - Đắt?  Sử dụng trường, tham số hay toàn cục
  - Cố cho quan hệ nhẹ nhất có thể
- Nhận diện sự phụ thuộc
- 45

> **Ghi chú giảng viên:** Strive for real-world relationships.  Semantic, structural relationships should be associations.
Strive for the lightest relationships possible.  Dependency is the cheapest to keep, easiest to use, and benefits from encapsulation.
Is the relationship transient?  Will you need this relationship again and again, or do you just need it to do some work and then throw it away?  If its needed again and again, that is, if a thing appears to remain related to another thing even across the execution of one or more operations, then it is likely an association and should benefit from field visibility. Otherwise, the relationship may be transient and can have local, parameter, or global visibility.
Is the same instance shared across objects?  If many objects at runtime need it again and again and they share the same instance, maybe you should pass it around as a parameter. If there is only one instance in existence in the whole process, set it up as a managed global (for example, Singleton design pattern).  If the same instance is not shared, then having a local copy will suffice (local visibility).
How long does the instance take to create and destroy?  Is it expensive to connect and disconnect every time you need it?  If so, you would want to give the object field, parameter, or global visibility.

## Slide 46

- Thí dụ: Xác định sự phụ thuộc (trước)
- ICourseCatalogSystem
- + getCourseOfferings ( [in] forSemester : Semester) : CourseOfferingList
- <<interface>>
- Student
- - name
- - address
- - StudentID : int
- + addSchedule ( [in] aSchedule : Schedule )
- + getSchedule ( [in] forSemester : Semester ) : Schedule
- + hasPrerequisites ( [in] forCourseOffering : CourseOffering ) : boolean
- # passed ( [in] aCourseOffering : CourseOffering ) : boolean
- <<Entity>>
- RegistrationController
- + // submit schedule ()
- + // save schedule ()
- + // create schedule with offerings ()
- + // get course offerings ()
- <<Control>>
- 0..1
- 0..1
- + registrant
- 0..*
- 1
- + courseCatalog
- Schedule
- - semester : Semester
- + submit ()
- + //save ()
- # any conflicts? ()
- + //create with offerings()
- <<entity>>
- 0..*
- 1
- 0..1
- 0..1
- + currentSchedule
- CourseOffering
- - number : String = "100"
- - startTime : Time
- - endTime : Time
- - day : String
- + addStudent ( [in] aStudentSchedule : Schedule)
- + removeStudent ( [in] aStudentSchedule : Schedule)
- + new ()
- + setData ()
- <<Entity>>
- 0..*
- 0..4
- + primaryCourses
- 0..*
- 0..2
- alternateCourses
- 46

> **Ghi chú giảng viên:** This class diagram is a subset of the View of Participating Classes (VOPC) from the Register for Courses use case.
Up to this point, most of the relationships that we have defined have been associations (and aggregations).  Now we will see how some of these associations/aggregations are refined into dependencies.
The dependency shown above from Schedule to CourseOffering was previously defined in the Define Operations section to support the Schedule operation signatures.
Note: All association/aggregation relationships should be examined to see if they should be dependencies.  We have just chosen to work with a VOPC subset for this example.

## Slide 47

- Thí dụ: Xác định sự phụ thuộc (sau)
- ICourseCatalogSystem
- + getCourseOfferings ( [in] forSemester : Semester) : CourseOfferingList
- <<interface>>
- RegistrationController
- + // submit schedule ()
- + // save schedule ()
- + // create schedule with offerings ()
- + // get course offerings ()
- <<Control>>
- 0..1
- + registrant
- Schedule
- - semester : Semester
- + submit ()
- + //save ()
- # any conflicts? ()
- + //create with offerings()
- <<entity>>
- 0..*
- 0..1
- 0..1
- + currentSchedule
- CourseOffering
- - number : String = "100"
- - startTime : Time
- - endTime : Time
- - day : String
- + addStudent ( [in] aStudentSchedule : Schedule)
- + removeStudent ( [in] aStudentSchedule : Schedule)
- + new ()
- + setData ()
- <<Entity>>
- 0..*
- 0..4
- + primaryCourses
- 0..*
- 0..2
- alternateCourses
- Global visibility
- Parameter visibility
- Field visibility
- Field
- visibility
- Student
- - name
- - address
- - StudentID : int
- + addSchedule ( [in] aSchedule : Schedule )
- + getSchedule ( [in] forSemester : Semester ) : Schedule
- + hasPrerequisites ( [in] forCourseOffering : CourseOffering ) : boolean
- # passed ( [in] aCourseOffering : CourseOffering ) : boolean
- <<Entity>>
- 0..1
- 1
- 47

> **Ghi chú giảng viên:** This example demonstrates how an association on the class diagram provided on the previous slide has been refined into a dependency relationship.
During a registration session, the RegistrationController works with one Student, the registrant (the Student that is registering), and one Schedule, the current Schedule (the Student’s Schedule for the current semester). These instances need to be accessed by more than one of the RegistrationController’s operations, so field visibility is chosen from RegistrationController to Student and from RegistrationController to Schedule. Thus, the relationships remain associations.
A Student manages its own Schedules, so field visibility is chosen from Student to Schedule and the relationship remains an aggregation.
CourseOfferings are part of the semantics of what defines a Schedule (a Schedule is the courses a that a Student has selected for a semester).  Thus, field visibility is chosen from Schedule to CourseOffering and the relationships remain associations.
The Student class has several operations where CourseOffering appears in the parameter list.  Thus, parameter visibility is chosen from Student to CourseOffering.  This relationship was actually defined earlier in the Define Operations section.
It is envisioned that the course Catalog System may need to be accessed by multiple clients in the system, so global visibility was chosen, and the relationship becomes a dependency.  This is the only change that was made to the relationships shown on the previous slide.

## Slide 48

- Các bước thiết kế lớp
- Tạo các lớp thiết kế ban đầu
- Xác định các hoạt động
- Xác định các phương thức
- Xác định các trạng thái
- Xác định các thuộc tính
- Xác định các phụ thuộc
- Xác định các liên kết
- Xác định sự tổng quát hóa
- Giải quyết các xung đột usecase
- Đáp ứng các yêu cầu phi chức năng
- 48

![Slide 48 - Hình 1](images/Lesson13-ClassDesign/slide_48_img_1.png)

> **Ghi chú giảng viên:** We now are going to turn our attention to the remaining class associations, adding some Design-level refinements that drive the implementation.

## Slide 49

- Xác định các liên kết
- Mục đích
  - Làm tốt các liên kết còn lại
- Cân nhắc các nội dung:
  - Association vs. Aggregation
  - Aggregation vs. Composition
  - Attribute vs. Association
  - Navigability
  - Association class design
  - Multiplicity design
- 49

![Slide 49 - Hình 1](images/Lesson13-ClassDesign/slide_49_img_1.png)

> **Ghi chú giảng viên:** At this point, we have identified which class relationships should be dependencies.  Now it is time to design the details of the remaining associations.
Also, additional associations may need to be defined to support the method descriptions defined earlier.  Remember, to communicate between their instances, classes must have relationships with each other.
We will discuss each of the “things to look for” topics on subsequent slides, except for “Association vs. Aggregation,” which was discussed in the Use-Case Analysis module.

## Slide 50

- Hợp phần (Composition) là gì?
- Là một dạng của tổ hợp (aggregation), có quan hệ mạnh và cùng vòng đời
  - Bộ phận không thể sống sót khi thiếu tổng thể
- Whole
- Composition
- Part
- Part
- Whole
- 50

> **Ghi chú giảng viên:** Composition is a form of aggregation with strong ownership and coincident lifetimes of the part with the aggregate. The whole “owns” the part and is responsible for the creation and destruction of the part. The part is removed when the whole is removed.  The part may be removed (by the whole) before the whole is removed.
A solid filled diamond is attached to the end of an association path (on the “whole side”) to indicate composition. 
In some cases, composition can be identified as early as Analysis, but more often it is not until Design that such decisions can be made confidently.  That is why composition is introduced here rather than in Use-Case Analysis.

## Slide 51

- Shared Aggregation
- Non-shared Aggregation
- Tổ hợp: Chia sẻ hay không chia sẻ
- By definition, composition is non-shared aggregation
- Whole
- Part
- 1..*
- 0..*
- Multiplicity > 1
- Multiplicity = 1
- Multiplicity = 1
- 1
- Whole
- Part
- 1
- 0..*
- Whole
- Part
- 0..*
- Composition
- 51

> **Ghi chú giảng viên:** For composition, the multiplicity of the aggregate end may not exceed one (it is unshared). The aggregation is also unchangeable; that is, once established its links cannot be changed. Parts with multiplicity having a lower bound of 0 can be created after the aggregate itself, but once created, they live and die with it.  Such parts can also be explicitly removed before the death of the aggregate. 
Non-shared aggregation does not necessarily imply composition.
An aggregation relationship that has a multiplicity greater than one established for the aggregate is called “shared,” and destroying the aggregate does not necessarily destroy the parts. By implication, a shared aggregation forms a graph, or a tree with many roots.  
An example of shared aggregation may be between a University class and a Student class (the University being the “whole” and the Students being the “parts”).  With regards to registration, a Student does not make sense outside the context of a University, but a Student may be enrolled in classes in multiple Universities.

## Slide 52

- Tổ hợp hay hợp phần?
- Cân nhắc
  - Lifetimes of Class1 and Class2
- aggregation
- composition
- Class1
- Class2
- Class1
- Class2
- 52

> **Ghi chú giảng viên:** The use of association versus aggregation was discussed in the Use-Case Analysis module.  Here we discuss the use of “vanilla” aggregation versus composition.
Composition should be used over "plain" aggregation when there is a strong interdependency between the aggregate and the parts, where the definition of the aggregate is incomplete without the parts.  For example, it does not make sense to have an Order if there is nothing being ordered.
Composition should be used when the whole and part must have coincident lifetimes. Selection of aggregation or composition will determine how object creation and deletion are designed.

## Slide 53

- Thí dụ: Composition
- 1
- 0..*
- Schedule
- Student
- RegisterForCoursesForm
- 1
- 1
- RegistrationController
- 53

> **Ghi chú giảng viên:** This slide demonstrates two examples of composition.
The top graphic demonstrates how a previous aggregation relationship has been refined into a composition relationship. The relationship from Student to Schedule is modeled as a composition because if you got rid of the Student, you would get rid of any Schedules for that Student.
The bottom graphic demonstrates how a previous association relationship has been refined into a composition relationship.  It was decided that an instance of a RegistrationController would NEVER exist outside the context of a particular Register For Courses Student session. Thus, since the RegisterForCoursesForm represents a particular Register For Courses session, a RegistrationController would NEVER exist outside of the context of a particular RegisterForCoursesForm. When a MaintainScheduleForm is created, an instance of RegistrationController should always be created.  When MaintainScheduleForm is deleted, the instance of the RegistrationController should always be deleted. Thus, because they now have coincident lifetimes, composition is used instead of an association.

## Slide 54

- Thuộc tính và hợp phần
- Sử dụng hợp phần khi:
  - Các thuộc tính cần định danh độc lập
  - Nhiều lớp có cùng các thuộc tính
  - Các thuộc tính có cấu trúc phức tạp và có thuộc tính của chính nó
  - Các thuộc tính có hành vi phức tạp
  - Các thuộc tính có các quan hệ
- Nếu khác đi, nên sử dụng thuộc tính
- 54

> **Ghi chú giảng viên:** A property of a class is something that the class knows about.  You can model a class property as a class (with a composition relationship), or as a set of attributes of the class. In other words, you can use composition to model an attribute. 
The decision whether to use a class and composition, or a set of attributes, depends on the following:
Do the properties need to have independent identity, such that they can be referenced from a number of objects?  If so, use a class and composition.
Do a number of classes need to have the same properties? If so, use a class and composition.
Do the properties have a complex structure, properties, and behavior of their own?  If so, use a class (or classes) and composition.
Otherwise, use attributes.
The decision of whether to use attributes or a composition association to a separate class may also be determined based on the degree of coupling between the concepts being represented. When the concepts being modeled are tightly connected, use attributes.  When the concepts are likely to change independently, use composition.

## Slide 55

- Thí dụ: Attributes vs. Composition
- Composition of separate class
- Attribute
- Student
- - name
- - address
- - nextAvailID : int
- - StudentID : int
- - dateofBirth : Date
- + addSchedule ()
- + getSchedule ()
- + delete Schedule ()
- + hasPrerequisites ()
- # hasPassed ()
- <<entity>>
- Schedule
- + submit ()
- + //save ()
- # any conflicts? ()
- + //create with offerings ()
- + new ()
- + passed ()
- <<entity>>
- - semester : Semester
- 0..*
- 1
- 55

> **Ghi chú giảng viên:** In this example, Semester is not a property that requires independent identity, nor does it have a complex structure.  Thus, it was modeled as an attribute of Schedule.  
On the other hand, the relationship from Student to Schedule is modeled as a composition rather than an attribute because Schedule has a complex structure and properties of its own.

## Slide 56

- Nhắc lại: Navigability là gì?
- Chỉ báo khả năng di chuyển từ một lớp đang được liên kết tới lớp đích sử dụng liên kết
- RegistrationController
- <<Control>>
- CourseOffering
- <<Entity>>
- Schedule
- <<Entity>>
- 56

> **Ghi chú giảng viên:** The navigability property on a role indicates that it is possible to navigate from an associating class to the target class using the association. This may be implemented in a number of ways: by direct object references, by associative arrays, hash-tables, or any other implementation technique that allows one object to reference another. 
Navigability is indicated by an open arrow placed on the target end of the association line next to the target class (the one being navigated to). The default value of the navigability property is true (associations are bi-directional by default).
In the course registration example, the association between the Schedule and the Course Offering is navigable in both directions. That is, a Schedule must know the Course Offering assigned to the Schedule and the Course Offering must know the Schedules it has been placed in. 
When no arrowheads are shown, the association is assumed to be navigable in both directions.
In the case of the associations between Schedule and Registration Controller, the Registration Controller must know its Schedules, but the Schedules have no knowledge of the Registration Controllers (or other classes, since many things have addresses) associated with the address. As a result, the navigability property of the Registration Controller end of the association is turned off.

## Slide 57

- Khả năng dịch chuyển: Hướng nào thực sự cần thiết?
- Xem xét biểu đồ tương tác
- Thậm chí khi đòi hỏi cả 2 hướng, 1 hướng vẫn có thể đáp ứng
  - Navigability in one direction is infrequent
  - Number of instances of one class is small
- ?
- 0..4
- 0..*
- + primaryCourses
- CourseOffering
- Schedule
- <<Entity>>
- <<Entity>>
- 0..4
- 0..*
- + primaryCourses
- CourseOffering
- Schedule
- <<Entity>>
- <<Entity>>
- 0..4
- 0..*
- + primaryCourses
- CourseOffering
- Schedule
- <<Entity>>
- <<Entity>>
- 57

> **Ghi chú giảng viên:** During Use-Case Analysis, associations (and aggregations) may have been assumed to be bi-directional (that is, communication may occur in both directions).
During Class Design, the association’s navigability needs to be refined so that only the required communication gets implemented. 
Navigation is readdressed in Class Design because we now understand the responsibilities and collaborations of the classes better than we did in Use-Case Analysis. We also want to refine the relationships between classes.Two-way relationships are more difficult and expensive to implement than one-way relationships.  Thus, one of the goals in Class Design is the reduction of two-way (bi-directional) relationships into one-way (unidirectional) relationships.
The need for navigation is revealed by the use cases and scenarios.  The navigability defined in the class model must support the message structure designed in the interaction diagrams.
In some circumstances even if two-way navigation is required, a one-way association may suffice.  For example, you can use one-way association if navigation in one of the directions is very infrequent and does not have stringent performance requirements, or the number of instances of one of the classes is very small.

## Slide 58

- Thí dụ: Navigability Refinement
- Total number of Schedules is small, or
- Never need a list of the Schedules on which the CourseOffering appears
- Total number of CourseOfferings is small, or
- Never need a list of CourseOfferings on a Schedule
- Total number of CourseOfferings and Schedules are not small
- Must be able to navigate in both directions
- 0..4
- 0..*
- + primaryCourses
- CourseOffering
- Schedule
- <<Entity>>
- <<Entity>>
- 0..4
- 0..*
- + primaryCourses
- CourseOffering
- Schedule
- <<Entity>>
- <<Entity>>
- 0..4
- 0..*
- + primaryCourses
- CourseOffering
- Schedule
- <<Entity>>
- <<Entity>>
- 58

> **Ghi chú giảng viên:** In Situation 1:  Implement only the Schedule-to-CourseOffering direction.  If navigation is required in the other direction (that is, if a list of Schedules on which the CourseOffering appears is needed), it is implemented by searching all of the Schedule instances and checking the CourseOfferings that appear on them.
In Situation 2:  Implement only the CourseOffering-to-Schedule direction.  If navigation is required in the other direction (that is, if a list of CourseOfferings on a Schedule is needed), it is implemented by searching all of the CourseOffering instances and checking the Schedules on which they appear.
For the example in this course, the first option (navigation from Schedule to the Primary CourseOfferings) was chosen.
Note: This navigation decision holds true for the navigability from Schedule to the alternate CourseOfferings, as well.

## Slide 59

- Lớp liên kết
- Lớp được “đính”với 1 liên kết
- Chứa các thuộc tính của liên kết
- Có 1 thể hiện mỗi liên kết
- ScheduleOfferingInfo
- - status
- + // is selected ()
- + // mark as selected ()
- + // mark as cancelled ()
- <<Entity>>
- CourseOffering
- <<Entity>>
- Schedule
- <<Entity>>
- 0..*
- 0..4
- + primaryCourses
- + alternateCourses
- 0..*
- 0..2
- PrimaryScheduleOfferingInfob
- - grade
- + // is enrolled in? ()
- + // mark as enrolled in ()
- + // mark as committed ()
- <<Entity>>
- 59

> **Ghi chú giảng viên:** An association class is a class that is connected to an association.  It is a full-fledged class and can contain attributes, operations, and other associations.
Association classes allow you to store information about the relationship itself.  The association class includes information that is not appropriate for, or does not belong in, the classes at either end of the relationship.  
There is an instance of the association class for every instance of the relationship (that is, for every link).
In many cases, association classes are used to resolve many-to-many relationships, as shown in the example above.  In this case, a Schedule includes multiple primary CourseOfferings and a CourseOffering can appear on multiple schedules as a primary.  Where would a Student’s grade for a primary CourseOffering “live”?  It cannot be stored in Schedule because a Schedule contains multiple primary CourseOfferings.  It cannot be stored in CourseOffering because the same CourseOffering can appear on multiple Schedules as primary. Grade is really an attribute of the relationship between a Schedule and a primary CourseOffering. 
The same is true of the status of a CourseOffering, primary or alternate, on a particular Schedule.
Thus, association classes were created to contain such information.  Two classes related by generalization were created to leverage the similarities between what must be maintained for primary and alternate CourseOfferings.   Remember, Students can only enroll in and receive a grade in a primary CourseOffering, not an alternate.

## Slide 60

- Thí dụ: Thiết kế lớp liên kết
- Design Decisions
- CourseOffering
- <<Entity>>
- Schedule
- <<Entity>>
- 0..*
- 0..4
- + primaryCourses
- + alternateCourses
- 0..*
- 0..2
- PrimaryScheduleOfferingInfob
- - grade
- + // is enrolled in? ()
- + // mark as enrolled in ()
- + // mark as committed ()
- <<Entity>>
- CourseOffering
- <<Entity>>
- Schedule
- <<Entity>>
- 1
- 0..*
- - theCourseOffering
- + alternateCourses
- 0..*
- 0..2
- PrimaryScheduleOfferingInfob
- - grade
- + // is enrolled in? ()
- + // mark as enrolled in ()
- + // mark as committed ()
- <<Entity>>
- - primaryCourseOfferingInfo
- 0..4
- 1
- 60

> **Ghi chú giảng viên:** If there are attributes on the association itself (represented by "association classes"), create a design class to represent the “association class,” with the appropriate attributes. Interpose this class between the other two classes, and by establishing associations with appropriate multiplicity between the association class and the other two classes.
The above example demonstrates how an association class can be further designed. 
When defining the navigability between the resulting classes, it was decided not to provide navigation directly to CourseOffering from Schedule (must go through PrimaryScheduleOfferingInfo). 
Note: Association class design needs to be done only if the implementation does not directly support association classes and an exact visual model of the implementation is required. The above example is hypothetical.  It is not included in the Course Registration Model provided with the course since the additional design details because only complicated the Design Model.

## Slide 61

- Multiplicity = 1, or Multiplicity = 0..1
  - Có thể được thể hiện trực tiếp như giá trị đơn hay con trỏ
  - Không cần thiết kế thêm
- Multiplicity > 1
  - Không thể sử dụng giá trị đơn hay con trỏ
  - Cần thiết kế thêm
- Thiết kế ứng số
- Needs a container for CourseOfferings
- 0..1
- 0..*
- <<Entity>>
- <<Entity>>
- Professor
- CourseOffering
- + Instructor
- 0..1
- 0..*
- <<Entity>>
- <<Entity>>
- Professor
- CourseOffering
- + Instructor
- 61

> **Ghi chú giảng viên:** Multiplicity is the number of instances that participate in an association.  Initial estimates of multiplicity made during analysis must be updated and refined during design.
All association and aggregation relationships must have multiplicity specified.
For associations with a multiplicity of 1 or 0..1, further design is not usually required, as the relationship can be implemented as a simple value or a pointer.
For associations with a multiplicity upper bound that is greater than 1, additional decisions need to be made.  This is usually designed using “container” classes.  A container class is a class whose instances are collections of other objects.  Common container classes include sets, lists, dictionaries, stacks, and queues.

## Slide 62

- Các lựa chọn thiết kế ứng số
- Explicit Modeling of a Container Class
- Detail Container via Note
- 0..1
- 0..*
- <<Entity>>
- <<Entity>>
- Professor
- CourseOffering
- + Instructor
- 0..1
- 0..*
- <<Entity>>
- Professor
- CourseOfferingList
- + Instructor
- <<Entity>>
- CourseOffering
- 0..1
- 0..*
- <<Entity>>
- Professor
- + Instructor
- <<Entity>>
- CourseOffering
- List
- 62

> **Ghi chú giảng viên:** The design of a relationship with a multiplicity greater than one can be modeled in multiple ways.  You can explicitly model a container class, or you can just indicate what kind of container class will be used.  The latter approach keeps the diagrams from getting too cluttered with very detailed implementation decisions.  However, the former approach may be useful if you want to do code generation from your model. 
Another option that is a more refined version of the first approach is to use a parameterized class (template) as the container class.  This is discussed in more detail on the next few slides.

## Slide 63

- Lớp tham số là gì (template)?
- Định nghĩa lớp xác định họ các lớp khác
- Thường được dùng cho các lớp container
  - Một số lớp container chung:
    - Sets, lists, dictionaries, stacks, queues
- ParameterizedClass
- Formal Arguments
- List
- Item
- 63

> **Ghi chú giảng viên:** In the UML, parameterized classes are also known as templates.
The formal arguments are expressed as a parameter list (for example: [T: class, size: Int]).  
A parameterized class cannot be used directly; it must be instantiated to be used.  It is instantiated by supplying actual arguments for the formal arguments.  Instantiation is discussed on the next slide.
Container classes can be modeled as parameterized classes.  Common container classes, like List, from existing implementation libraries are often just noted as a standard approach, and are not modeled at all.  The standard mechanism is noted in the Design Document, or as a note on the Class diagram.
Consider your implementation language when deciding to use these.  Parameterized classes are not supported in every language.  For example, C++ supports templates, while Java does not.
See the language-specific appendices for more information.

## Slide 64

- Thể hiện 1 lớp tham số
- ParameterizedClass
- Formal Arguments
- InstantiatedClass
- ActualArgument
- <<bind>> (ActualArgument)
- 64

> **Ghi chú giảng viên:** Using a parameterized class requires that you specify a bound element (that is, actual arguments for the parameterized classes’ formal arguments).  
A dependency stereotyped with <<bind>> is used to specify that the source instantiates the parameterized class using the actual parameters.

## Slide 65

- Thí dụ: Thể hiện 1 lớp tham số
- Before
- After
- List
- Item
- CourseOfferingList
- ActualArgument
- <<bind>> (CourseOffering)
- <<Entity>>
- 1
- 0..*
- CourseOfferingList
- CourseOffering
- <<Entity>>
- 1
- 0..*
- 65

> **Ghi chú giảng viên:** Initially, we just defined a CourseOfferingList.  During Detailed Design, it is decided that the List class will be used as a base class for the CourseOfferingList.

## Slide 66

- Thiết kế ứng số: Khả năng lựa chọn
- Nếu liên kết là lựa chọn, nên tạo phương thức kiểm tra sự tồn tại của liên kết
- Professor
- CourseOffering
- + isTeaching () : boolean
- 0..1
- 0..*
- + hasProfessor () : boolean

> **Ghi chú giảng viên:** If a link is optional, an operation to test for the existence of the link should be added to the class.
For example, if a Professor can be on sabbatical, a suitable operation should be included in the Professor class to test for the existence of the CourseOffering link.

## Slide 67

- Tạo các lớp thiết kế ban đầu
- Xác định các hoạt động
- Xác định các phương thức
- Xác định các trạng thái
- Xác định các thuộc tính
- Xác định các phụ thuộc
- Xác định các liên kết
- Xác định các sự tổng quát hóa
- Giải quyết các xung đột usecase
- Thể hiện các yêu cầu phi chức năng
- Các bước thiết kế lớp
- Light
- 67

> **Ghi chú giảng viên:** In Analysis, inheritance that was intrinsic to the problem domain may have been defined.  Class Design is where generalizations are defined to improve/ease the implementation. Design is the real activity of inventing inheritance.

## Slide 68

- Tổng quát hóa
- Lớp chia sẻ cấu trúc hay hành vi với một hoặc nhiều lớp khác
- Quan hệ “là một dạng của”
- Superclass (Parent) (Ancestor)
- Generalization Relationship
- Subclasses (Child) (Descendants)
- Account
- + balance
- + name
- + number
- + withdraw ()
- + createStatement ()
- Checking
- Savings
- + getInterest ()
- 68

> **Ghi chú giảng viên:** As discussed in Concepts of Object Orientation, generalization is a relationship among classes where one class shares the structure and/or behavior of one or more classes.  This slide is repeated here for review purposes.
Generalization refines a hierarchy of abstractions in which a sub-class inherits from one or more super-classes.
Generalization is an “is a kind of” relationship. You should always be able to say that your generalized class “is a kind of” the parent class.
The terms “ancestor” and “descendent” may be used instead of “super-class” and “sub-class”.
In Analysis, generalization should be used only to model shared behavioral semantics (that is, generalization that passes the “"is a"” test). Generalization to promote and support reuse is determined in Design. In Analysis, the generalization should be used to reflect shared definitions/semantics. This promotes “brevity of expression.” The use of generalization makes the definitions of the abstractions easier to document and understand.  
When generalization is found, a common super-class is created to contain the common attributes, associations, aggregations, and operations. The common behavior is removed from the classes that are to become sub-classes of the common super-class. A generalization relationship is drawn from the sub-class to the super-class.

## Slide 69

- There are no direct instances of Animal
- Lion
- Tiger
- Animal
- + communicate ()
- + communicate ()
- + communicate ()
- Lớp trừu tượng và lớp cụ thể
- Lớp trừu tượng không có đối tượng
- Lớp cụ thể có thể có đối tượng
- All objects are either lions or tigers
- Abstract class
- Abstract operation
- Communication
- Discriminator
- 69

![Slide 69 - Hình 1](images/Lesson13-ClassDesign/slide_69_img_1.png)

> **Ghi chú giảng viên:** A class that exists only for other classes to inherit from it is an abstract class.  Classes that are to be used to instantiate objects are concrete classes.
An operation can also be tagged as abstract.  This means that no implementation exists for the operation in the class where it is specified.  A class that contains at least one abstract operation must be an abstract class.  Classes that inherit from an abstract class must provide implementations for the abstract operations. Otherwise, the operations are considered abstract within the subclass, and the subclass is considered abstract, as well.  Concrete classes have implementations for all operations.
In the UML, you designate a class as abstract by putting the class name in italics.  For abstract operations, you put the operation signature in italics. The name of the abstract item can also be shown in italics.  
A discriminator can be used to indicate on what basis the generalization/specialization occurred.  A discriminator describes a characteristic that differs in each of the subclasses.  In the above example, we generalized/specialized in the area of communication.

## Slide 70

- Name clashes on
- attributes or operations
- Repeated inheritance
- Vấn đề đa thừa kế
- Resolution of these problems is implementation-dependent
- AnimateObject
- Bird
- Animal
- + color
- + getColor ()
- FlyingThing
- + color
- + getColor ()
- Bird
- Animal
- + color
- + getColor ()
- FlyingThing
- + color
- + getColor ()
- 70

> **Ghi chú giảng viên:** In practice, multiple inheritance is a complex design problem and may lead to implementation difficulties.
In general, multiple inheritance causes problems if any of the multiple parents have structure or behavior that overlaps. If the class inherits from several classes, you must check how the relationships, operations, and attributes are named in the ancestors.
Specifically, there are two issues associated with multiple inheritance:
Name collisions: Both ancestors have attributes and/or operations with the same name. If the same name appears in several ancestors, you must describe what this means to the specific inheriting class, for example, by qualifying the name to indicate its source of declaration. 
Repeated inheritance: The same ancestor is being inherited by a descendant more than once. When this occurs, the inheritance hierarchy will have a "diamond shape" as shown above. The descendents end up with multiple copies of an ancestor.If you are using repeated inheritance, you must have a clear definition of its semantics; in most cases this is defined by the programming language supporting the multiple inheritance. 
In general, the programming language rules governing multiple inheritance are complex, and often difficult to use correctly. Therefore, it is recommended that you use multiple inheritance only when needed and always with caution. 
Note: You can use delegation as a workaround to multiple inheritance problems. Delegation is described later in this module.

## Slide 71

- Các ràng buộc tổng quát hóa
- Hoàn chỉnh
  - Cuối cây thừa kế
- Không hoàn chỉnh
  - Cây thừa kế có thể mở rộng
- Không giao nhau
  - Các lớp con loại trừ lẫn nhau
  - Không hỗ trợ đa thừa kế
- Chồng lấn
  - Các lớp con không loại trừ nhau
  - Hỗ trợ đa thừa kế
- 71

> **Ghi chú giảng viên:** The UML defines four standard constraints for generalization relationships:
Complete: This constraint indicates the end of the inheritance hierarchy.  All children in the generalization relationship have been defined in the model.  No more children can be defined. The “leaves” of the inheritance hierarchy cannot be specialized any further.  Use the Complete constraint to explicitly note that the generalization hierarchy has not been fully specified in the model. 
Incomplete: All children in the generalization relationship have not been defined in the model. More children may be defined. The “leaves” of the inheritance hierarchy may be specialized.  Use the Incomplete constraint to explicitly note that the generalization hierarchy has not been fully specified in the model.
The following two constraints only apply in the context of multiple inheritance:
Disjoint: An object of the parent cannot have more than one of the children as its type  (that is, subclasses are mutually exclusive). Disjoint is used to support the modeling of static classification, where an object cannot change its type at run-time.  
Overlapping: An object of the parent may have more than one of the children as its type.  Overlapping is used to support the modeling of dynamic classification, where an object can change its type at run-time.  It shows the potential types of an object.

## Slide 72

- Thí dụ
- Asset
- Real Estate
- Bank Account
- Security
- Savings
- Checking
- Stock
- Bond
- {disjoint}
- {disjoint,complete}
- {disjoint}
- End of inheritance hierarchy
- Multiple
- Inheritance
- not supported
- 72

> **Ghi chú giảng viên:** This example demonstrates the use of the Complete and Disjoint constraints:
Complete: The Savings and Checking classes cannot be specialized (a generalization relationship cannot be defined in which they are the parent). These classes (and any siblings) mark the end of the inheritance hierarchy.
Disjoint: A BankAccount object cannot be both a Savings and a Checking account (that is, no multiple inheritance where parents in the multiple inheritance are the children of BankAccount).

## Slide 73

- Thí dụ (tiếp)
- Vehicle
- AmphibiousVehicle
- WaterVehicle
- LandVehicle
- {overlapping}
- Multiple
- inheritance
- supported
- 73

![Slide 73 - Hình 1](images/Lesson13-ClassDesign/slide_73_img_1.png)
![Slide 73 - Hình 2](images/Lesson13-ClassDesign/slide_73_img_2.jpg)

> **Ghi chú giảng viên:** This example demonstrates the use of the overlapping constraint. The AmphibiousVehicle class can inherit from both LandVehicle and WaterVehicle, which both inherit from Vehicle.

## Slide 74

- Is this correct?
- Tổng quát hóa hay tổ hợp
- Thường nhầm lẫn
  - Tổng quát hóa thể hiện quan hệ “is a” hay “kind-of”
  - Tổ hợp thể hiện quan hệ “part-of”
- Window
- WindowWithScrollbar
- Scrollbar

> **Ghi chú giảng viên:** The key phrases “is a” and “part of” help to determine correct relationship.
With inheritance:
Keywords “is a”
One object
With Aggregation:
Keywords “part of”
Relates multiple objects
Is the above example a proper use of generalization?  If not, what would be a better way to model the information that maintains generalization“ "is a"” semantics?

## Slide 75

- Window
- WindowWithScrollbar
- Scrollbar
- Tổng quát hóa hay tổ hợp
- Scrollbar
- Window
- WindowWithScrollbar
- 1
- 1
- A WindowWithScrollbar “is a” Window
- A WindowWithScrollbar “contains a” Scrollbar
- 75

> **Ghi chú giảng viên:** In this example, Scrollbar is “part of” a WindowWithScrollbar and, as such, the relationship is an aggregation. WindowWithScrollbar, on the other hand, “is a” Window, so its relationship to Window is a generalization.

## Slide 76

- Do these classes follow the “is a” style of programming?
- Tổng quát hóa: chia sẻ thuộc tính/hành vi chung
- Tuân thủ dạng chương trình “is a”
- Khả năng thay thế lớp
- List
- + insertTop ([in] item)
- + insertBottom ([in] item)
- + removeTop ()
- + removeBottom ()
- + insert ([in] item, [in] position)
- Stack
- Lion
- Tiger
- Animal
- + communicate ()
- + communicate ()
- + communicate ()
- 76

> **Ghi chú giảng viên:** A subtype is a type of relationship expressed with inheritance.  A subtype specifies that the descendent is a type of the ancestor and must follow the rules of the “is a” style of programming.
The “is a” style of programming states that the descendent "is a" type of the ancestor and can fill in for all its ancestors in any situation.
The “is a” style of programming passes the Liskov Substitution Principle, which states: “If for each object O1 of type S there is an object O2 of type T such that for all programs P defined in terms of T, the behavior of P is unchanged when O1 is substituted for O2 then S is a subtype of T.”

## Slide 77

- List
- + insertTop ([in] item)
- + insertBottom ([in] item)
- + removeTop ()
- + removeBottom ()
- + insert ([in] item, [in] position)
- Stack
- Lion
- Tiger
- Animal
- + communicate ()
- + communicate ()
- + communicate ()
- Tổng quát hóa: chia sẻ thuộc tính/hành vi chung (tiếp)
- 77

> **Ghi chú giảng viên:** The classes on the left-hand side of the diagram do follow the "is a" style of programming: a Lion is an Animal and a Tiger is an animal.
The classes on the right  side of the diagram do not follow the “is a” style of programming: a Stack is not a List. Stack needs some of the behavior of a List but not all of the behavior. If a method expects a List, then the operation insert(position) should be successful.  If the method is passed a Stack, then the insert (position) will fail.

## Slide 78

- Tổng quát hóa: Chia sẻ thể hiện – phân mảnh
- Hỗ trợ việc tái sử dụng khi thể hiện lớp khác
- Không sử dụng được nếu lớp muốn sử dụng lại không có khả năng thay đổi
- List
- + insertTop ([in] item)
- + insertBottom ([in] item)
- + removeTop ()
- + removeBottom ()
- + insert ([in] item, [in] position)
- Stack
- SequentialContainer
- Stack
- + insertTop ([in] item)
- + removeTop ()
- List
- + insertBottom ([in] item)
- + removeBottom ()
- + insert ([in] item, [in] position)
- 78

> **Ghi chú giảng viên:** Factoring is useful if there are some services provided by a class that you want to leverage in the implementation of another class. 
When you factor, you extract the functionality you want to reuse and inherit from the new base class.

## Slide 79

- Tổng quát hóa: Chia sẻ thể hiện - ủy quyền
- Hỗ trợ tái sử dụng khi thể hiện lớp khác
- Có thể sử dụng được trong trường hợp lớp muốn sử dụng lại không có khả năng thay đổi
- List
- + insertTop ([in] item)
- + insertBottom ([in] item)
- + removeTop ()
- + removeBottom ()
- + insert ([in] item, [in] position)
- Stack
- List
- Stack
- 1
- 1
- + insertTop ([in] item)
- + removeTop ()
- 79

> **Ghi chú giảng viên:** With delegation, you use a composition relationship to “reuse” the desired functionality.  All operations that require the “reused” service are “passed through” to the contained class instance.
With delegation, you lose the benefit of polymorphic behavior, but you do have a model that more clearly expresses the nature of the domain (being that it is NOT "is a").  
This is commonly used by mix-ins.  Implementing mix-ins with composition permits run-time binding to objects rather than compile-time binding enforced by inheritance.
Note: You can also use delegation as a workaround to multiple inheritance problems discussed earlier.  Have the sub-class inherit from one of the super-classes, and then use aggregation from the subclass to access the structure and behaviors of the other classes.

## Slide 80

- push() and pop() can access methods of List but instances
- of Stack cannot
- Thể hiện thừa kế
- Các hoạt động, thuộc tính và quan hệ của lớp cha không được nhìn thấy bởi client của lớp dẫn xuất
- Lớp dẫn xuất phải xác định tất cả các truy cập tới lớp cha
- List
- + insertTop ([in] item)
- + insertBottom ([in] item)
- + removeTop ()
- + removeBottom ()
- + insert ([in] item, [in] position)
- Stack
- <<implementation>>

> **Ghi chú giảng viên:** An <<implementation>> stereotype can be used to model implementation inheritance.  Implementation inheritance is where the implementation of a specific element is inherited or reused.
Implementation inheritance often leads to illogical inheritance hierarchies that are difficult to understand and to maintain. Therefore, it is recommended that you use inheritance only for implementation reuse, unless something else is recommended in using your programming language. Maintenance of this kind of reuse is usually quite tricky. 
In the above example, any change in the class List can imply large changes of all classes inheriting from the class List. Be aware of this and inherit only stable classes. Inheritance will actually freeze the implementation of the class List because changes to it are too expensive.

## Slide 81

- Manufacturer A
- Manufacturer B
- Manufacturer C
- OO Principle:Encapsulation
- Đa hình
- Khả năng ẩn giấu nhiều thể hiện khác nhau dưới một giao diện
- 81

> **Ghi chú giảng viên:** Polymorphism was first introduced in the Concepts of Object Orientation module. This slide is repeated here for review purposes. 
The Greek term polymorphos means “having many forms”. Every implementation of the interface must implement at least the interface.  The implementation can in some cases implement more than the interface.

## Slide 82

- Tổng quát hóa: Thể hiện đa hình
- Without Polymorphism
- if animal = “Lion” then
  - Lion communicate
- else if animal = “Tiger” then
  - Tiger communicate
- end
- With Polymorphism
- Animal communicate
- Lion
- Tiger
- Animal
- + communicate ()
- + communicate ()
- + communicate ()
- 82

![Slide 82 - Hình 1](images/Lesson13-ClassDesign/slide_82_img_1.png)

> **Ghi chú giảng viên:** Inheritance provides a way to implement polymorphism in cases where polymorphism is implemented the same way for a set of classes.  This means that abstract base classes that simply declare inherited operations, but which have no implementations of the operations, can be replaced with interfaces.  Inheritance can now be restricted to inheritance of implementations only, if desired.
Polymorphism is not generalization; generalization is one way to implement polymorphism.  Polymorphism through generalization is the ability to define alternate methods for ancestor class operations in the descendent classes.  This can reduce the amount of code to be written, as well as help abstract the interface to descendent classes.
Polymorphism is an advantage of inheritance realized during implementation and at run time.
Programming environments that support polymorphism use dynamic binding, meaning that the actual code to execute is determined at run time rather than compile time.

## Slide 83

- Đa hình: Sử dụng giao diện hay tổng quát hóa
- Giao diện hỗ trợ thể hiện độc lập tính đa hình
  - Các quan hệ hiện thực hóa có thể liên kết chéo trên cây tổng quát hóa
- Giao diện là các đặc tả thuần túy
  - Lớp cơ sở trừu tượng có thể xác định các hành vi và liên kết
- Giao diện độc lập với thừa kế
  - Tổng quát hóa để sử dụng lại các thể hiện
  - Giao diện để sử dụng lại các đặc tả hành vi
- Tổng quát hóa cung cấp phương thức thể hiện đa hình
- 83

> **Ghi chú giảng viên:** There are several differences between the use of generalization (abstract base classes) and interfaces:
Interfaces allow us to define polymorphism in a declarative way, unrelated to implementation.  Two elements are polymorphic with respect to a set of behaviors if they realize the same interfaces.  Interfaces are orthogonal to class inheritance lineage; two different classifiers may realize the same interface but be unrelated in their class hierarchies.
Interfaces are purely specifications of behavior (a set of operation signatures). An abstract base class may define attributes and associations as well.
Interfaces are totally independent of inheritance. Generalization is employed to re-use implementations; interfaces are employed to re-use and formalize behavioral specifications
Generalization provides a way to implement polymorphism in cases where polymorphism is implemented the same way for a set of classes. The use of generalization to support polymorphism was discussed earlier in this module.

## Slide 84

- Tính đa hình thông qua thiết kế tổng quát hóa
- Cung cấp giao diện chỉ cho lớp con?
  - Thiết kế lớp cha là lớp trừu tượng
  - Tất cả phương thức được thể hiện bởi lớp dẫn xuất
- Cung cấp giao diện và hành vi cho lớp con?
  - Thiết kế lớp cha như lớp cụ thể với các phương thức mặc định
  - Cho phép các hoạt động đa hình
- Cung cấp giao diện và hành vi bắt buộc đối với các lớp dẫn xuất?
  - Thiết kế lớp cha là lớp cụ thể
  - Không cho phép hoạt động đa hình
- 84

> **Ghi chú giảng viên:** When designing the use of generalization to support polymorphism, there are three basic decisions that must be made:
Do you want to provide a function’s interface only to descendant classes?  If so, design the ancestor as an abstract class, and only design methods for the descendent classes.
Do you want to provide a function’s interface and default behavior to descendent classes?  If so, design the ancestor as a concrete class with a default method, and allow descendents to redefine the method.
Do you want to provide a function’s interface and mandatory behavior to descendent classes?  If so, design the ancestor as a concrete class and disallow descendents from defining their own method for the operations.

## Slide 85

- Metamorphosis exists in the real world.
- How should it be modeled?
- Biến hình
- Biến hình
  - 1.  Sự thay đổi hình dạng, cấu trúc hoặc chức năng; thí dụ sự chuyển đổi từ nòng nọc sang ếch.
  - 2.  Thay đổi được ghi nhận như tính chất, hình dạng và điều kiện.
  - ~ Webster’s New World Dictionary, Simon & Schuster, Inc., 1979
- 85

## Slide 86

- Thí dụ: Biến hình
- Trong trường đại học, sinh viên chính quy và sinh viên bán thời gian (vừa học vừa làm)
  - Full-time students have an expected graduation date but part-time students do not
  - Part-time students may take a maximum of three courses but there is no maximum for full-time students
- FullTimeStudent
- + name
- + address
- + studentID
- + gradDate
- PartTimeStudent
- + name
- + address
- + maxNumCourses
- + studentID

## Slide 87

- What happens if a
- part-time student
- becomes a full-time
- student?
- Mô hình hóa biến hình
- Có thể tạo một quan hệ tổng quát hóa
- FullTimeStudent
- Student
- + name
- + address
- + studentID
- + gradDate
- PartTimeStudent
- + maxNumCourses

## Slide 88

- Thừa kế có thể được sử dụng để mô hình cấu trúc, hành vi hay các quan hệ chung của các phần đang thay đổi
- Mô hình hóa biến hình – các tiếp cận khác
- Student
- + name
- + address
- + studentID
- FullTimeStudent
- + gradDate
- PartTimeStudent
- + maxNumCourses
- Student
- + name
- + address
- + studentID
- FullTimeClassification
- + gradDate
- PartTimeClassification
- + maxNumCourses
- Classification
- 1
- 1
- 88

> **Ghi chú giảng viên:** This example shows the “before” and “after” with regard to implementing metamorphosis.

## Slide 89

- Mô hình hóa biến hình
- Biến hình đạt được bằng cách đối tượng “nói” với các phần đang thay đổi
- : Student
- : FullTimeClassification
- : StudentManager
- : PartTimeClassification
- 2 : \delete\
- 3 : \create\
- 1 : \changeToFullTime\

## Slide 90

- Biến hình và tính mềm dẻo
- Kỹ thuật này bổ sung tính mềm dẻo cho mô hình
- studentID
- 1
- 1
- ResidentInformation
- 1
- 0..1
- Classification
- ParttimeClassification
- + maxNumCourses
- FulltimeClassification
- + gradDate
- + dorm
- + room
- + roomKeyID
- Student
- + name
- + address
- + studentID

> **Ghi chú giảng viên:** In this example, a student might also live on campus.  In this case, there is a dorm identifier, a room number, and a room key number.
ResidentInformation is just a hypothetical class.  It does not exist in the Course Registration model supplied with the course materials.

## Slide 91

- Class Design Steps
- Tạo các lớp thiết kế ban đầu
- Xác định các hoạt động
- Xác định các phương thức
- Xác định các trạng thái
- Xác định các thuộc tính
- Xác định các phụ thuộc
- Xác định các liên kết
- Xác định các sự tổng quát hóa
- Giải quyết các xung đột usecase
- Thể hiện các yêu cầu phi chức năng
- 91

> **Ghi chú giảng viên:** The purpose of this step is to prevent concurrency conflicts caused when two or more use cases access instances of the design class simultaneously, in potentially inconsistent ways.

## Slide 92

- Xử lý xung đột usecase
- Nhiều usecase có thể đồng thời truy cập tới các đối tượng thiết kế
- Các lựa chọn
  - Sử dụng thông báo đồng bộ => thứ tự xử lý: first-come first-serve
  - Nhận diện các hoạt động (hoặc code) để bảo vệ
  - Áp dụng các cơ chế điều khiển truy cập
    - Hàng đợi thông báo
    - Token
    - Cơ chế khóa khác
- Phụ thuộc vào môi trường thể hiện
- 92

> **Ghi chú giảng viên:** One of the difficulties with proceeding use case-by-use case through the design process is that two or more use cases may simultaneously attempt to invoke operations on design objects in potentially conflicting ways. In these cases, concurrency conflicts must be identified and resolved explicitly.
If synchronous messaging is used, execution of an operation will block subsequent calls to the objects until the operation completes. Synchronous messaging implies a first-come first-served ordering to message processing. This may resolve the concurrency conflict, as in cases where all messages have the same priority, or where every message runs within the same execution thread. In cases where an object may be accessed by different threads of execution, explicit mechanisms must be used to prevent or resolve the concurrency conflict.
For each object that may be accessed concurrently by different threads of execution, identify the code sections that must be protected from simultaneous access. If code is not available, identify which operations must be protected. 
Next, select or design appropriate access control mechanisms to prevent conflicting simultaneous access. Examples of these mechanisms include message queuing to serialize access, use of semaphores (or “tokens”) to allow access to only one thread at a time, or other variants of locking mechanisms. 
The choice of mechanism tends to be highly implementation —dependent, and typically varies with the programming language and operating environment. See the project-specific Design Guidelines for guidance on selecting concurrency mechanisms.

## Slide 93

- Class Design Steps
- Tạo các lớp thiết kế ban đầu
- Xác định các hoạt động
- Xác định các phương thức
- Xác định các trạng thái
- Xác định các thuộc tính
- Xác định các phụ thuộc
- Xác định các liên kết
- Xác định các sự tổng quát hóa
- Giải quyết các xung đột usecase
- Thể hiện các yêu cầu phi chức năng
- 93

> **Ghi chú giảng viên:** The purpose of this step is to prevent concurrency conflicts caused when two or more use cases access instances of the design class simultaneously, in potentially inconsistent ways.

## Slide 94

- Giải quyết các yêu cầu phi chức năng
- Analysis Class
- Analysis Mechanism(s)
- Student
- Schedule
- CourseOffering
- Course
- RegistrationController
- Persistency, Security
- Persistency, Legacy Interface
- Persistency, Legacy Interface
- Distribution
- Persistency, Security
- DesignGuidelines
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
- SomeDesignClass
- 94

> **Ghi chú giảng viên:** The design classes should be refined to handle general non-functional requirements as stated in the Design Guidelines specific to the project. Important inputs to this step are the non-functional requirements on a class that may already be stated in its special requirements and responsibilities. Such requirements are often specified in terms of what architectural (analysis) mechanisms are needed to realize the class. In this step the class is refined to incorporate the design mechanisms corresponding to these analysis mechanisms.
If you remember, the available design mechanisms were identified and characterized by the architect during Identify Design Mechanisms and were documented in the Design Guidelines.
In this step, the designer should, for each design mechanism needed, qualify as many characteristics as possible, giving ranges where appropriate. 
Several general design guidelines and mechanisms that need to be taken into consideration when classes are designed, including: 
How to use existing products and components
How to adapt to the programming language
How to distribute objects
How to achieve acceptable performance 
How to achieve certain security levels
How to handle errors