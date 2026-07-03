from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from ..database import get_db
from ..matching import score_job
from ..models import JobPosting, MatchScore, ResumeProfile, UserPreferences, UserProfile
from ..schemas import JobIngest, JobOut, MatchOut
from ..security import get_current_user

router = APIRouter(prefix="/jobs", tags=["jobs"])


@router.post("/ingest", response_model=list[JobOut])
def ingest_jobs(
    payload: list[JobIngest],
    db: Session = Depends(get_db),
    current_user: UserProfile = Depends(get_current_user),
) -> list[JobPosting]:
    _ = current_user
    created: list[JobPosting] = []
    for record in payload:
        job = JobPosting(**record.model_dump())
        db.add(job)
        created.append(job)

    db.commit()
    for job in created:
        db.refresh(job)

    return created


@router.get("/matches", response_model=list[MatchOut])
def score_matches(
    db: Session = Depends(get_db),
    current_user: UserProfile = Depends(get_current_user),
) -> list[MatchOut]:
    user_id = current_user.id
    resume = db.query(ResumeProfile).filter(ResumeProfile.user_id == user_id).first()
    prefs = db.query(UserPreferences).filter(UserPreferences.user_id == user_id).first()
    if not resume or not prefs:
        raise HTTPException(status_code=400, detail="User resume and preferences are required")

    jobs = db.query(JobPosting).all()
    out: list[MatchOut] = []

    db.query(MatchScore).filter(MatchScore.user_id == user_id).delete()

    for job in jobs:
        score = score_job(resume, prefs, job)
        match = MatchScore(
            user_id=user_id,
            job_id=job.id,
            technical_score=score["technical"],
            experience_score=score["experience"],
            location_score=score["location"],
            salary_score=score["salary"],
            final_score=score["final"],
            rationale=score["rationale"],
        )
        db.add(match)

        out.append(
            MatchOut(
                job_id=job.id,
                title=job.title,
                company=job.company,
                final_score=score["final"],
                technical_score=score["technical"],
                experience_score=score["experience"],
                location_score=score["location"],
                salary_score=score["salary"],
                rationale=score["rationale"],
            )
        )

    db.commit()
    out.sort(key=lambda item: item.final_score, reverse=True)
    return out
