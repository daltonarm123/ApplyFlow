from __future__ import annotations

import uuid
from datetime import datetime
from typing import Any, Optional

from pydantic import BaseModel


class ResumeCreate(BaseModel):
    file_name: str


class ResumeRead(BaseModel):
    id: uuid.UUID
    user_id: uuid.UUID
    file_name: str
    raw_text: Optional[str] = None
    skills: Optional[list[str]] = None
    experience: Optional[list[dict[str, Any]]] = None
    education: Optional[list[dict[str, Any]]] = None
    projects: Optional[list[dict[str, Any]]] = None
    certifications: Optional[list[str]] = None
    summary: Optional[str] = None
    experience_level: Optional[str] = None
    created_at: datetime

    class Config:
        from_attributes = True
