from pydantic import BaseModel, Field


class StudentCreate(BaseModel):
    name: str = Field(..., min_length=1, examples=["Aarav Sharma"])
    email: str = Field(
        ...,
        pattern=r"^[\w\.-]+@[\w\.-]+\.\w+$",
        examples=["aarav@example.com"],
    )
    age: int = Field(..., ge=1, le=120, examples=[20])


class StudentUpdate(BaseModel):
    name: str | None = Field(default=None, min_length=1, examples=["Aarav Sharma"])
    email: str | None = Field(
        default=None,
        pattern=r"^[\w\.-]+@[\w\.-]+\.\w+$",
        examples=["aarav@example.com"],
    )
    age: int | None = Field(default=None, ge=1, le=120, examples=[20])


class StudentResponse(StudentCreate):
    id: str

    model_config = {"from_attributes": True}
