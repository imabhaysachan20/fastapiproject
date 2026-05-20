from pydantic import BaseModel

from schemas.course_schema import CourseResponse
from schemas.student_schema import StudentResponse


class PaginationMeta(BaseModel):
    page: int
    page_size: int
    total_items: int
    total_pages: int


class PaginatedStudentsResponse(BaseModel):
    items: list[StudentResponse]
    meta: PaginationMeta


class PaginatedCoursesResponse(BaseModel):
    items: list[CourseResponse]
    meta: PaginationMeta
