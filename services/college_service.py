from uuid import uuid4

from sqlalchemy.orm import Session

from db.models import Course, Student
from schemas.course_schema import CourseCreate, CourseUpdate
from schemas.enrollment_schema import EnrollmentCreate, EnrollmentResponse
from schemas.pagination_schema import PaginationMeta
from schemas.student_schema import StudentCreate, StudentUpdate


class StudentEmailAlreadyExistsError(Exception):
    pass


class CourseNameAlreadyExistsError(Exception):
    pass


def create_student(db: Session, student: StudentCreate) -> Student:
    existing_student = db.query(Student).filter(Student.email == student.email).first()
    if existing_student:
        raise StudentEmailAlreadyExistsError

    student_data = Student(id=str(uuid4()), **student.model_dump())
    db.add(student_data)
    db.commit()
    db.refresh(student_data)
    return student_data


def get_all_students(db: Session) -> list[Student]:
    return db.query(Student).all()


def get_students_paginated(db: Session, page: int, page_size: int) -> tuple[list[Student], PaginationMeta]:
    total_items = db.query(Student).count()
    total_pages = (total_items + page_size - 1) // page_size
    offset = (page - 1) * page_size
    students = db.query(Student).offset(offset).limit(page_size).all()

    return students, PaginationMeta(
        page=page,
        page_size=page_size,
        total_items=total_items,
        total_pages=total_pages,
    )


def get_student_by_id(db: Session, student_id: str) -> Student | None:
    return db.query(Student).filter(Student.id == student_id).first()


def update_student(db: Session, student_id: str, student: StudentUpdate) -> Student | None:
    student_data = get_student_by_id(db, student_id)
    if student_data is None:
        return None

    update_data = student.model_dump(exclude_unset=True)

    if "email" in update_data:
        existing_student = db.query(Student).filter(Student.email == update_data["email"]).first()
        if existing_student and existing_student.id != student_id:
            raise StudentEmailAlreadyExistsError

    for key, value in update_data.items():
        setattr(student_data, key, value)

    db.commit()
    db.refresh(student_data)
    return student_data


def delete_student(db: Session, student_id: str) -> Student | None:
    student_data = get_student_by_id(db, student_id)
    if student_data is None:
        return None

    db.delete(student_data)
    db.commit()
    return student_data


def create_course(db: Session, course: CourseCreate) -> Course:
    existing_course = db.query(Course).filter(Course.name == course.name).first()
    if existing_course:
        raise CourseNameAlreadyExistsError

    course_data = Course(id=str(uuid4()), **course.model_dump())
    db.add(course_data)
    db.commit()
    db.refresh(course_data)
    return course_data


def get_all_courses(db: Session) -> list[Course]:
    return db.query(Course).all()


def get_courses_paginated(db: Session, page: int, page_size: int) -> tuple[list[Course], PaginationMeta]:
    total_items = db.query(Course).count()
    total_pages = (total_items + page_size - 1) // page_size
    offset = (page - 1) * page_size
    courses = db.query(Course).offset(offset).limit(page_size).all()

    return courses, PaginationMeta(
        page=page,
        page_size=page_size,
        total_items=total_items,
        total_pages=total_pages,
    )


def get_course_by_id(db: Session, course_id: str) -> Course | None:
    return db.query(Course).filter(Course.id == course_id).first()


def update_course(db: Session, course_id: str, course: CourseUpdate) -> Course | None:
    course_data = get_course_by_id(db, course_id)
    if course_data is None:
        return None

    update_data = course.model_dump(exclude_unset=True)

    if "name" in update_data:
        existing_course = db.query(Course).filter(Course.name == update_data["name"]).first()
        if existing_course and existing_course.id != course_id:
            raise CourseNameAlreadyExistsError

    for key, value in update_data.items():
        setattr(course_data, key, value)

    db.commit()
    db.refresh(course_data)
    return course_data


def delete_course(db: Session, course_id: str) -> Course | None:
    course_data = get_course_by_id(db, course_id)
    if course_data is None:
        return None

    db.delete(course_data)
    db.commit()
    return course_data


def enroll_student_in_course(db: Session, enrollment: EnrollmentCreate) -> EnrollmentResponse | str:
    student = get_student_by_id(db, enrollment.student_id)
    if student is None:
        return "student_not_found"

    course = get_course_by_id(db, enrollment.course_id)
    if course is None:
        return "course_not_found"

    if course not in student.courses:
        student.courses.append(course)
        db.commit()
        db.refresh(student)

    return EnrollmentResponse(
        student_id=student.id,
        course_ids=[course.id for course in student.courses],
    )


def get_all_enrollments(db: Session) -> list[EnrollmentResponse]:
    students = db.query(Student).all()
    return [
        EnrollmentResponse(
            student_id=student.id,
            course_ids=[course.id for course in student.courses],
        )
        for student in students
        if student.courses
    ]


def get_enrollment_by_student_id(db: Session, student_id: str) -> EnrollmentResponse | None:
    student = get_student_by_id(db, student_id)
    if student is None or not student.courses:
        return None

    return EnrollmentResponse(
        student_id=student.id,
        course_ids=[course.id for course in student.courses],
    )
