from datetime import datetime

from pydantic import BaseModel, EmailStr, Field


class UserCreate(BaseModel):
    email: EmailStr
    age: int = Field(..., ge=0)
    is_active: bool = True


class UserUpdate(BaseModel):
    email: EmailStr | None = None
    age: int | None = Field(default=None, ge=0)
    is_active: bool | None = None


class UserResponse(BaseModel):
    id: int
    email: EmailStr
    age: int
    is_active: bool
    created_at: datetime

    model_config = {"from_attributes": True}
