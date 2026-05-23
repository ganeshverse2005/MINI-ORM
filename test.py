import Database as d

engine = d.Engine.Engine(
    host="localhost",
    port="5432",
    username="postgres",
    password="1234",
    dialect="postgre",
    adapter="psycopg2"
)

db = d.Database(engine, "university_db")


class Department(d.Table.Table):
    db = db

    id = d.Column.Column("INTEGER", primary_key=True, autoincrement=True)
    name = d.Column.Column("VARCHAR", max_length=100, nullable=False, unique=True)
    building = d.Column.Column("VARCHAR", max_length=100)
    phone = d.Column.Column("VARCHAR", max_length=20)
    budget = d.Column.Column("DECIMAL", precision=12, scale=2, min_value=0)


class Student(d.Table.Table):
    db = db

    id = d.Column.Column("INTEGER", primary_key=True, autoincrement=True)
    roll_no = d.Column.Column("VARCHAR", max_length=30, nullable=False, unique=True)
    first_name = d.Column.Column("VARCHAR", max_length=50, nullable=False)
    last_name = d.Column.Column("VARCHAR", max_length=50, nullable=False)
    email = d.Column.Column("VARCHAR", max_length=120, nullable=False, unique=True)
    phone = d.Column.Column("VARCHAR", max_length=20)
    age = d.Column.Column("INTEGER", min_value=15, max_value=100)
    gender = d.Column.Column("ENUM", enum_values=["male", "female", "other"])
    admission_year = d.Column.Column("INTEGER", min_value=1900)
    status = d.Column.Column("ENUM", enum_values=["active", "graduated", "dropped"])


class Professor(d.Table.Table):
    db = db

    id = d.Column.Column("INTEGER", primary_key=True, autoincrement=True)
    employee_no = d.Column.Column("VARCHAR", max_length=30, nullable=False, unique=True)
    first_name = d.Column.Column("VARCHAR", max_length=50, nullable=False)
    last_name = d.Column.Column("VARCHAR", max_length=50, nullable=False)
    email = d.Column.Column("VARCHAR", max_length=120, nullable=False, unique=True)
    phone = d.Column.Column("VARCHAR", max_length=20)
    salary = d.Column.Column("DECIMAL", precision=12, scale=2, min_value=0)
    designation = d.Column.Column(
        "ENUM",
        enum_values=["assistant_professor", "associate_professor", "professor", "hod"]
    )


class Course(d.Table.Table):
    db = db

    id = d.Column.Column("INTEGER", primary_key=True, autoincrement=True)
    code = d.Column.Column("VARCHAR", max_length=20, nullable=False, unique=True)
    title = d.Column.Column("VARCHAR", max_length=150, nullable=False)
    credits = d.Column.Column("INTEGER", nullable=False, min_value=1, max_value=6)
    semester = d.Column.Column("INTEGER", min_value=1, max_value=8)
    course_type = d.Column.Column("ENUM", enum_values=["core", "elective", "lab"])


class Enrollment(d.Table.Table):
    db = db

    id = d.Column.Column("INTEGER", primary_key=True, autoincrement=True)
    student_id = d.Column.Column("INTEGER", nullable=False)
    course_id = d.Column.Column("INTEGER", nullable=False)
    semester = d.Column.Column("INTEGER", nullable=False, min_value=1, max_value=8)
    academic_year = d.Column.Column("VARCHAR", max_length=20, nullable=False)
    grade = d.Column.Column("ENUM", enum_values=["A", "B", "C", "D", "F", "I"])


class Classroom(d.Table.Table):
    db = db

    id = d.Column.Column("INTEGER", primary_key=True, autoincrement=True)
    room_no = d.Column.Column("VARCHAR", max_length=20, nullable=False, unique=True)
    building = d.Column.Column("VARCHAR", max_length=100, nullable=False)
    capacity = d.Column.Column("INTEGER", nullable=False, min_value=1)


class Timetable(d.Table.Table):
    db = db

    id = d.Column.Column("INTEGER", primary_key=True, autoincrement=True)
    course_id = d.Column.Column("INTEGER", nullable=False)
    professor_id = d.Column.Column("INTEGER", nullable=False)
    classroom_id = d.Column.Column("INTEGER", nullable=False)
    day = d.Column.Column(
        "ENUM",
        enum_values=["monday", "tuesday", "wednesday", "thursday", "friday", "saturday"]
    )
    start_time = d.Column.Column("TIME", nullable=False)
    end_time = d.Column.Column("TIME", nullable=False)


class Exam(d.Table.Table):
    db = db

    id = d.Column.Column("INTEGER", primary_key=True, autoincrement=True)
    course_id = d.Column.Column("INTEGER", nullable=False)
    exam_type = d.Column.Column("ENUM", enum_values=["midterm", "final", "quiz", "assignment"])
    exam_date = d.Column.Column("DATE", nullable=False)
    total_marks = d.Column.Column("INTEGER", nullable=False, min_value=1)


class Result(d.Table.Table):
    db = db

    id = d.Column.Column("INTEGER", primary_key=True, autoincrement=True)
    student_id = d.Column.Column("INTEGER", nullable=False)
    exam_id = d.Column.Column("INTEGER", nullable=False)
    marks_obtained = d.Column.Column("FLOAT", nullable=False, min_value=0)


class LibraryBook(d.Table.Table):
    db = db

    id = d.Column.Column("INTEGER", primary_key=True, autoincrement=True)
    isbn = d.Column.Column("VARCHAR", max_length=30, nullable=False, unique=True)
    title = d.Column.Column("VARCHAR", max_length=200, nullable=False)
    author = d.Column.Column("VARCHAR", max_length=100)
    publisher = d.Column.Column("VARCHAR", max_length=100)
    copies = d.Column.Column("INTEGER", nullable=False, min_value=0)


class BookIssue(d.Table.Table):
    db = db

    id = d.Column.Column("INTEGER", primary_key=True, autoincrement=True)
    book_id = d.Column.Column("INTEGER", nullable=False)
    student_id = d.Column.Column("INTEGER", nullable=False)
    issue_date = d.Column.Column("DATE", nullable=False)
    due_date = d.Column.Column("DATE", nullable=False)
    return_date = d.Column.Column("DATE")
    fine_amount = d.Column.Column("DECIMAL", precision=8, scale=2, default=0, min_value=0)


class FeePayment(d.Table.Table):
    db = db

    id = d.Column.Column("INTEGER", primary_key=True, autoincrement=True)
    student_id = d.Column.Column("INTEGER", nullable=False)
    amount = d.Column.Column("DECIMAL", precision=10, scale=2, nullable=False, min_value=0)
    payment_date = d.Column.Column("DATE", nullable=False)
    payment_mode = d.Column.Column("ENUM", enum_values=["cash", "card", "upi", "bank_transfer"])
    status = d.Column.Column("ENUM", enum_values=["paid", "pending", "failed"])

q = (
    d.Query.QueryObject()

    .select(
        Student.id,
        Student.first_name,
        Student.age,
        Course.title,
        Course.credits,
        Enrollment.grade,
        Professor.first_name,
        Timetable.day,
        Classroom.room_no,
        FeePayment.amount,
        FeePayment.status
    )

    .fromm(Student)

    .join(
        Enrollment,
        Student.id == Enrollment.student_id,
        "INNER"
    )

    .join(
        Course,
        Enrollment.course_id == Course.id,
        "INNER"
    )

    .join(
        Timetable,
        Course.id == Timetable.course_id,
        "INNER"
    )

    .join(
        Professor,
        Timetable.professor_id == Professor.id,
        "INNER"
    )

    .join(
        Classroom,
        Timetable.classroom_id == Classroom.id,
        "INNER"
    )

    .join(
        FeePayment,
        Student.id == FeePayment.student_id,
        "LEFT"
    )

    .filterby(
        (
            (
                (
                    (Student.age >= 18) &
                    (Student.age <= 22)
                )
                &
                (
                    (Student.status == "active") |
                    (Enrollment.grade == "A")
                )
            )
            |
            (
                (
                    (Course.credits >= 4) &
                    (Course.semester <= 6)
                )
                &
                (
                    (Professor.salary >= 60000) |
                    (Professor.designation == "hod")
                )
            )
        )
        &
        (
            (
                (FeePayment.status == "paid") |
                (FeePayment.amount >= 7000)
            )
            &
            (
                (Timetable.day == "monday") |
                (Timetable.day == "wednesday") |
                (Timetable.day == "friday")
            )
        )
    )
)

rows = d.Query.QueryExecutor.execute_query(
    q,
    engine,
    "university_db",
    False
)


print(rows[3])