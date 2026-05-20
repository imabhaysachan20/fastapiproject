from pydantic import BaseModel, Field


class UserRegister(BaseModel):
    email: str = Field(
        ...,
        pattern=r"^[\w\.-]+@[\w\.-]+\.\w+$",
        examples=["admin@example.com"],
    )
    password: str = Field(..., min_length=6, max_length=72, examples=["secret123"])
    role: str = Field(..., pattern=r"^(admin|student)$", examples=["student"])


class UserLogin(BaseModel):
    email: str = Field(..., examples=["admin@example.com"])
    password: str = Field(..., max_length=72, examples=["secret123"])


class UserResponse(BaseModel):
    id: str
    email: str
    role: str

    model_config = {"from_attributes": True}


class TokenResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"
