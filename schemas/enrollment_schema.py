from pydantic import BaseModel, Field


class EnrollmentCreate(BaseModel):
    student_id: str = Field(..., min_length=1, examples=["student-uuid"])
    course_id: str = Field(..., min_length=1, examples=["course-uuid"])


class EnrollmentResponse(BaseModel):
    student_id: str
    course_ids: list[str]
