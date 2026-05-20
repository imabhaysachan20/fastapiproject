from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from db.database import get_db
from schemas.enrollment_schema import EnrollmentCreate, EnrollmentResponse
from services import auth_service, college_service


router = APIRouter(prefix="/enrollments", tags=["Enrollments"])


@router.post("/", response_model=EnrollmentResponse, status_code=status.HTTP_201_CREATED)
def enroll_student(
    enrollment: EnrollmentCreate,
    db: Session = Depends(get_db),
    _current_user=Depends(auth_service.require_roles(["admin", "student"])),
):
    result = college_service.enroll_student_in_course(db, enrollment)

    if result == "student_not_found":
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Student not found",
        )

    if result == "course_not_found":
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Course not found",
        )

    return result


@router.get("/", response_model=list[EnrollmentResponse])
def get_enrollments(
    db: Session = Depends(get_db),
    _current_user=Depends(auth_service.require_roles(["admin"])),
):
    return college_service.get_all_enrollments(db)


@router.get("/students/{student_id}", response_model=EnrollmentResponse)
def get_student_enrollments(
    student_id: str,
    db: Session = Depends(get_db),
    _current_user=Depends(auth_service.require_roles(["admin", "student"])),
):
    enrollment = college_service.get_enrollment_by_student_id(db, student_id)
    if enrollment is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Enrollment not found for student",
        )
    return enrollment
