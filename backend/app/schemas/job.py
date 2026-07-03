from __future__ import annotations

import uuid
from datetime import datetime
from typing import Optional

from pydantic import BaseModel


class JobCreate(BaseModel):
    title: str
    company: str
    location: Optional[str] = None
    job_type: Optional[str] = None
    description: Optional[str] = None
    requirements: Optional[str] = None
    salary_min: Optional[float] = None
    salary_max: Optional[float] = None
    apply_url: Optional[str] = None
    source: str = "manual"
    external_id: Optional[str] = None


class JobRead(BaseModel):
    id: uuid.UUID
    external_id: Optional[str] = None
    source: str
    title: str
    company: str
    location: Optional[str] = None
    job_type: Optional[str] = None
    description: Optional[str] = None
    salary_min: Optional[float] = None
    salary_max: Optional[float] = None
    salary_currency: str = "USD"
    apply_url: Optional[str] = None
    required_skills: Optional[list[str]] = None
    experience_level: Optional[str] = None
    posted_at: Optional[datetime] = None
    created_at: datetime

    # AI match score (populated when user context is available)
    match_score: Optional[float] = None

    class Config:
        from_attributes = True


class JobFilter(BaseModel):
    query: Optional[str] = None
    location: Optional[str] = None
    job_type: Optional[str] = None        # remote/hybrid/onsite/internship/full-time
    experience_level: Optional[str] = None
    salary_min: Optional[float] = None
    salary_max: Optional[float] = None
    min_match_score: Optional[float] = None
    limit: int = 20
    offset: int = 0
