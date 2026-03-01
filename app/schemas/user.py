"""User schemas."""

from datetime import datetime
from typing import Optional

from pydantic import BaseModel, EmailStr, Field

from app.models.user import RoleEnum


class UserBase(BaseModel):
    """Base user schema."""

    email: EmailStr
    full_name: str = Field(..., min_length=1, max_length=255)
    phone: Optional[str] = None
    bio: Optional[str] = None


class UserCreate(UserBase):
    """User creation schema."""

    password: str = Field(..., min_length=8, max_length=100)
    role: RoleEnum = RoleEnum.MEMBER
    trainer_id: Optional[int] = None


class UserUpdate(BaseModel):
    """User update schema."""

    full_name: Optional[str] = Field(None, min_length=1, max_length=255)
    phone: Optional[str] = None
    bio: Optional[str] = None
    is_active: Optional[bool] = None
    trainer_id: Optional[int] = None


class UserResponse(UserBase):
    """User response schema."""

    id: int
    is_active: bool
    role: str
    role_id: int
    trainer_id: Optional[int] = None
    created_at: datetime

    class Config:
        from_attributes = True


class UserListResponse(UserResponse):
    """User list response with role name."""

    pass


class AssignTrainerRequest(BaseModel):
    """Assign member to trainer."""

    trainer_id: int
