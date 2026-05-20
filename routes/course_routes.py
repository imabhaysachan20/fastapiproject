from fastapi import APIRouter, Depends, HTTPException, Query, Response, status
from sqlalchemy.orm import Session

from db.database import get_db
from schemas.course_schema import CourseCreate, CourseResponse, CourseUpdate
from schemas.pagination_schema import PaginatedCoursesResponse
from services import auth_service, college_service


router = APIRouter(prefix="/courses", tags=["Courses"])


@router.post("/", response_model=CourseResponse, status_code=status.HTTP_201_CREATED)
def register_course(
    course: CourseCreate,
    db: Session = Depends(get_db),
    _current_user=Depends(auth_service.require_roles(["admin"])),
):
    try:
        return college_service.create_course(db, course)
    except college_service.CourseNameAlreadyExistsError:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Course with this name already exists",
        )


@router.get("/", response_model=list[CourseResponse])
def get_courses(
    db: Session = Depends(get_db),
    _current_user=Depends(auth_service.require_roles(["admin", "student"])),
):
    return college_service.get_all_courses(db)


@router.get("/admin/paginated", response_model=PaginatedCoursesResponse)
def get_courses_paginated(
    page: int = Query(default=1, ge=1),
    page_size: int = Query(default=10, ge=1, le=100),
    db: Session = Depends(get_db),
    _current_user=Depends(auth_service.require_roles(["admin"])),
):
    courses, meta = college_service.get_courses_paginated(db, page, page_size)
    return PaginatedCoursesResponse(items=courses, meta=meta)


@router.get("/{course_id}", response_model=CourseResponse)
def get_course(
    course_id: str,
    db: Session = Depends(get_db),
    _current_user=Depends(auth_service.require_roles(["admin", "student"])),
):
    course = college_service.get_course_by_id(db, course_id)
    if course is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Course not found",
        )
    return course


@router.put("/{course_id}", response_model=CourseResponse)
def update_course(
    course_id: str,
    course: CourseUpdate,
    db: Session = Depends(get_db),
    _current_user=Depends(auth_service.require_roles(["admin"])),
):
    try:
        updated_course = college_service.update_course(db, course_id, course)
    except college_service.CourseNameAlreadyExistsError:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Course with this name already exists",
        )

    if updated_course is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Course not found",
        )

    return updated_course


@router.delete("/{course_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_course(
    course_id: str,
    db: Session = Depends(get_db),
    _current_user=Depends(auth_service.require_roles(["admin"])),
):
    deleted_course = college_service.delete_course(db, course_id)
    if deleted_course is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Course not found",
        )

    return Response(status_code=status.HTTP_204_NO_CONTENT)
