from __future__ import annotations

import uuid
from typing import Optional

from fastapi import APIRouter, Depends, Query
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.database import get_db
from app.dependencies import get_current_user
from app.models.job import Job
from app.models.resume import Resume
from app.models.user import User
from app.schemas.job import JobFilter, JobRead
from app.services.job_aggregator import aggregate_jobs
from app.services.job_matcher import score_job_match

router = APIRouter(prefix="/api/jobs", tags=["jobs"])


@router.get("/search", response_model=list[JobRead])
async def search_jobs(
    query: str = Query("software engineer"),
    location: str = Query(""),
    job_type: Optional[str] = Query(None),
    experience_level: Optional[str] = Query(None),
    limit: int = Query(20, ge=1, le=50),
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """
    Search jobs from external sources, persist new ones, and return with AI match scores.
    """
    # Fetch from aggregated external sources
    raw_jobs = await aggregate_jobs(query=query, location=location, limit=limit)

    # Upsert jobs into DB
    job_objects: list[Job] = []
    for raw in raw_jobs:
        # Skip if already in DB
        existing = await db.execute(
            select(Job).where(
                Job.external_id == raw.get("external_id"),
                Job.source == raw.get("source"),
            )
        )
        existing_job = existing.scalar_one_or_none()
        if existing_job:
            job_objects.append(existing_job)
            continue

        job = Job(
            external_id=raw.get("external_id"),
            source=raw.get("source", "unknown"),
            title=raw.get("title", ""),
            company=raw.get("company", ""),
            location=raw.get("location"),
            job_type=raw.get("job_type"),
            description=raw.get("description"),
            salary_min=raw.get("salary_min"),
            salary_max=raw.get("salary_max"),
            apply_url=raw.get("apply_url"),
            posted_at=raw.get("posted_at"),
            required_skills=raw.get("required_skills") or [],
            experience_level=raw.get("experience_level"),
        )
        db.add(job)
        job_objects.append(job)

    await db.flush()

    # Get user's active resume for scoring
    resume_result = await db.execute(
        select(Resume)
        .where(Resume.user_id == current_user.id)
        .order_by(Resume.created_at.desc())
        .limit(1)
    )
    resume = resume_result.scalar_one_or_none()

    user_prefs = {
        "preferred_locations": current_user.preferred_locations,
        "preferred_salary_min": current_user.preferred_salary_min,
        "preferred_salary_max": current_user.preferred_salary_max,
    }

    # Score each job
    result_jobs: list[JobRead] = []
    for job in job_objects:
        scores = score_job_match(
            resume={"skills": resume.skills or [], "experience_level": resume.experience_level} if resume else {},
            job={
                "required_skills": job.required_skills or [],
                "experience_level": job.experience_level,
                "location": job.location,
                "job_type": job.job_type,
                "salary_min": job.salary_min,
                "salary_max": job.salary_max,
            },
            user_prefs=user_prefs,
            resume_embedding=resume.embedding if resume else None,
            job_embedding=job.embedding,
        )
        job_read = JobRead.model_validate(job)
        job_read.match_score = scores["match_score"]

        # Apply filters
        if job_type and job.job_type and job_type.lower() not in job.job_type.lower():
            continue
        if experience_level and job.experience_level and experience_level.lower() != job.experience_level.lower():
            continue

        result_jobs.append(job_read)

    # Sort by match score descending
    result_jobs.sort(key=lambda j: j.match_score or 0, reverse=True)
    return result_jobs[:limit]


@router.get("/", response_model=list[JobRead])
async def list_saved_jobs(
    limit: int = Query(20, ge=1, le=100),
    offset: int = Query(0, ge=0),
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """Return jobs already saved in the database."""
    result = await db.execute(
        select(Job).order_by(Job.created_at.desc()).limit(limit).offset(offset)
    )
    return result.scalars().all()


@router.get("/{job_id}", response_model=JobRead)
async def get_job(
    job_id: uuid.UUID,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    result = await db.execute(select(Job).where(Job.id == job_id))
    job = result.scalar_one_or_none()
    if not job:
        from fastapi import HTTPException
        raise HTTPException(status_code=404, detail="Job not found")
    return job
