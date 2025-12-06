from pydantic import BaseModel, EmailStr
from app.models.enums import UserRole
from datetime import datetime

class UserBase(BaseModel):
    email: EmailStr
    full_name: str
    phone: str | None = None
    role: UserRole = UserRole.CLIENT

class UserCreate(UserBase):
    password: str

class UserResponse(UserBase):
    id: int
    is_active: bool
    created_at: datetime | None = None
    class Config:
        from_attributes = True