from pydantic import BaseModel, Field


class CourseCreate(BaseModel):
    name: str = Field(..., min_length=1, examples=["Computer Science"])
    description: str = Field(..., min_length=1, examples=["Introduction to programming and systems."])
    duration: str = Field(..., min_length=1, examples=["6 months"])


class CourseUpdate(BaseModel):
    name: str | None = Field(default=None, min_length=1, examples=["Computer Science"])
    description: str | None = Field(
        default=None,
        min_length=1,
        examples=["Introduction to programming and systems."],
    )
    duration: str | None = Field(default=None, min_length=1, examples=["6 months"])


class CourseResponse(CourseCreate):
    id: str

    model_config = {"from_attributes": True}
