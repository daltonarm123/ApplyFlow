from __future__ import annotations

import uuid
from datetime import datetime

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from app.database import get_db
from app.dependencies import get_current_user
from app.models.application import Application
from app.models.job import Job
from app.models.resume import Resume
from app.models.user import User
from app.schemas.application import ApplicationCreate, ApplicationRead, ApplicationUpdate
from app.services.job_matcher import score_job_match

router = APIRouter(prefix="/api/applications", tags=["applications"])


@router.post("/", response_model=ApplicationRead, status_code=201)
async def create_application(
    payload: ApplicationCreate,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    # Verify job exists
    job_result = await db.execute(select(Job).where(Job.id == payload.job_id))
    job = job_result.scalar_one_or_none()
    if not job:
        raise HTTPException(status_code=404, detail="Job not found")

    # Get resume for scoring
    if payload.resume_id:
        resume_result = await db.execute(
            select(Resume).where(Resume.id == payload.resume_id, Resume.user_id == current_user.id)
        )
        resume = resume_result.scalar_one_or_none()
        if not resume:
            raise HTTPException(status_code=404, detail="Resume not found")
    else:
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

    application = Application(
        user_id=current_user.id,
        job_id=payload.job_id,
        resume_id=resume.id if resume else None,
        notes=payload.notes,
        match_score=scores["match_score"],
        skill_score=scores["skill_score"],
        experience_score=scores["experience_score"],
        location_score=scores["location_score"],
        salary_score=scores["salary_score"],
        score_breakdown=scores,
        status="queued",
    )
    db.add(application)
    await db.flush()

    # Reload with job joined
    await db.refresh(application)
    result = await db.execute(
        select(Application)
        .options(selectinload(Application.job))
        .where(Application.id == application.id)
    )
    return result.scalar_one()


@router.get("/", response_model=list[ApplicationRead])
async def list_applications(
    status: str | None = Query(None),
    limit: int = Query(50, ge=1, le=200),
    offset: int = Query(0, ge=0),
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    query = (
        select(Application)
        .options(selectinload(Application.job))
        .where(Application.user_id == current_user.id)
        .order_by(Application.created_at.desc())
        .limit(limit)
        .offset(offset)
    )
    if status:
        query = query.where(Application.status == status)
    result = await db.execute(query)
    return result.scalars().all()


@router.get("/stats", response_model=dict)
async def application_stats(
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """Return dashboard analytics."""
    result = await db.execute(
        select(Application.status, func.count(Application.id).label("count"))
        .where(Application.user_id == current_user.id)
        .group_by(Application.status)
    )
    rows = result.all()
    counts = {row.status: row.count for row in rows}
    total = sum(counts.values())
    applied = counts.get("applied", 0)
    interview = counts.get("interview", 0)
    offer = counts.get("offer", 0)

    return {
        "total": total,
        "by_status": counts,
        "response_rate": round(interview / applied * 100, 1) if applied else 0,
        "interview_rate": round(interview / total * 100, 1) if total else 0,
        "offer_rate": round(offer / total * 100, 1) if total else 0,
    }


@router.get("/{application_id}", response_model=ApplicationRead)
async def get_application(
    application_id: uuid.UUID,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    result = await db.execute(
        select(Application)
        .options(selectinload(Application.job))
        .where(Application.id == application_id, Application.user_id == current_user.id)
    )
    app = result.scalar_one_or_none()
    if not app:
        raise HTTPException(status_code=404, detail="Application not found")
    return app


@router.patch("/{application_id}", response_model=ApplicationRead)
async def update_application(
    application_id: uuid.UUID,
    payload: ApplicationUpdate,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    result = await db.execute(
        select(Application).where(Application.id == application_id, Application.user_id == current_user.id)
    )
    application = result.scalar_one_or_none()
    if not application:
        raise HTTPException(status_code=404, detail="Application not found")

    for field, value in payload.model_dump(exclude_unset=True).items():
        setattr(application, field, value)

    if payload.status == "applied" and not application.applied_at:
        application.applied_at = datetime.utcnow()

    db.add(application)
    await db.flush()

    result = await db.execute(
        select(Application)
        .options(selectinload(Application.job))
        .where(Application.id == application_id)
    )
    return result.scalar_one()


@router.delete("/{application_id}", status_code=204)
async def delete_application(
    application_id: uuid.UUID,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    result = await db.execute(
        select(Application).where(Application.id == application_id, Application.user_id == current_user.id)
    )
    application = result.scalar_one_or_none()
    if not application:
        raise HTTPException(status_code=404, detail="Application not found")
    await db.delete(application)
