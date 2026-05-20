from fastapi import APIRouter, Depends, HTTPException, Response, status
from sqlalchemy.orm import Session

from db.database import get_db
from schemas.student_schema import StudentCreate, StudentResponse, StudentUpdate
from services import auth_service, college_service


router = APIRouter(prefix="/students", tags=["Students"])


@router.post("/", response_model=StudentResponse, status_code=status.HTTP_201_CREATED)
def register_student(
    student: StudentCreate,
    db: Session = Depends(get_db),
    _current_user=Depends(auth_service.require_roles(["admin"])),
):
    try:
        return college_service.create_student(db, student)
    except college_service.StudentEmailAlreadyExistsError:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Student with this email already exists",
        )


@router.get("/", response_model=list[StudentResponse])
def get_students(
    db: Session = Depends(get_db),
    _current_user=Depends(auth_service.require_roles(["admin"])),
):
    return college_service.get_all_students(db)


@router.get("/{student_id}", response_model=StudentResponse)
def get_student(
    student_id: str,
    db: Session = Depends(get_db),
    _current_user=Depends(auth_service.require_roles(["admin"])),
):
    student = college_service.get_student_by_id(db, student_id)
    if student is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Student not found",
        )
    return student


@router.put("/{student_id}", response_model=StudentResponse)
def update_student(
    student_id: str,
    student: StudentUpdate,
    db: Session = Depends(get_db),
    _current_user=Depends(auth_service.require_roles(["admin"])),
):
    try:
        updated_student = college_service.update_student(db, student_id, student)
    except college_service.StudentEmailAlreadyExistsError:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Student with this email already exists",
        )

    if updated_student is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Student not found",
        )

    return updated_student


@router.delete("/{student_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_student(
    student_id: str,
    db: Session = Depends(get_db),
    _current_user=Depends(auth_service.require_roles(["admin"])),
):
    deleted_student = college_service.delete_student(db, student_id)
    if deleted_student is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Student not found",
        )

    return Response(status_code=status.HTTP_204_NO_CONTENT)
