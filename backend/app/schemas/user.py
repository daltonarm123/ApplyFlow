from __future__ import annotations

import uuid
from datetime import datetime
from typing import Optional

from pydantic import BaseModel, EmailStr


class UserBase(BaseModel):
    email: EmailStr
    full_name: Optional[str] = None


class UserCreate(UserBase):
    password: str


class UserUpdate(BaseModel):
    full_name: Optional[str] = None
    preferred_locations: Optional[str] = None
    preferred_job_types: Optional[str] = None
    preferred_salary_min: Optional[str] = None
    preferred_salary_max: Optional[str] = None


class UserRead(UserBase):
    id: uuid.UUID
    is_active: bool
    is_premium: bool
    created_at: datetime
    preferred_locations: Optional[str] = None
    preferred_job_types: Optional[str] = None
    preferred_salary_min: Optional[str] = None
    preferred_salary_max: Optional[str] = None

    class Config:
        from_attributes = True


class Token(BaseModel):
    access_token: str
    token_type: str = "bearer"


class TokenData(BaseModel):
    user_id: Optional[str] = None
