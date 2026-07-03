from __future__ import annotations

import uuid
from datetime import datetime
from typing import Any, Optional

from pydantic import BaseModel

from app.schemas.job import JobRead


class ApplicationCreate(BaseModel):
    job_id: uuid.UUID
    resume_id: Optional[uuid.UUID] = None
    notes: Optional[str] = None


class ApplicationUpdate(BaseModel):
    status: Optional[str] = None  # queued/applied/rejected/interview/offer/withdrawn
    notes: Optional[str] = None
    cover_letter: Optional[str] = None


class ApplicationRead(BaseModel):
    id: uuid.UUID
    user_id: uuid.UUID
    job_id: uuid.UUID
    resume_id: Optional[uuid.UUID] = None
    match_score: Optional[float] = None
    skill_score: Optional[float] = None
    experience_score: Optional[float] = None
    location_score: Optional[float] = None
    salary_score: Optional[float] = None
    score_breakdown: Optional[dict[str, Any]] = None
    status: str
    applied_at: Optional[datetime] = None
    notes: Optional[str] = None
    cover_letter: Optional[str] = None
    auto_applied: Optional[str] = None
    created_at: datetime
    updated_at: datetime
    job: Optional[JobRead] = None

    class Config:
        from_attributes = True
