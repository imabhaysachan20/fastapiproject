from fastapi import APIRouter, Depends, HTTPException, Query, Response, status
from sqlalchemy.orm import Session

from db.database import get_db
from schemas.pagination_schema import PaginatedStudentsResponse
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


@router.get("/", response_model=PaginatedStudentsResponse)
def get_students(
    page: int = Query(default=1, ge=1),
    page_size: int = Query(default=10, ge=1, le=100),
    db: Session = Depends(get_db),
    _current_user=Depends(auth_service.require_roles(["admin"])),
):
    students, meta = college_service.get_students_paginated(db, page, page_size)
    return PaginatedStudentsResponse(items=students, meta=meta)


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
