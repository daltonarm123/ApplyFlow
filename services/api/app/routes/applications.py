from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import func
from sqlalchemy.orm import Session

from ..database import get_db
from ..models import Application, ApplicationStatus, MatchScore, UserPreferences, UserProfile
from ..queue import enqueue_application_id
from ..schemas import (
    AutoApplyQueueRequest,
    AutoApplyQueueResponse,
    DashboardSummary,
)
from ..security import get_current_user

router = APIRouter(prefix="/applications", tags=["applications"])


@router.post("/auto-queue", response_model=AutoApplyQueueResponse)
def auto_queue_applications(
    payload: AutoApplyQueueRequest,
    db: Session = Depends(get_db),
    current_user: UserProfile = Depends(get_current_user),
) -> AutoApplyQueueResponse:
    user_id = current_user.id
    prefs = db.query(UserPreferences).filter(UserPreferences.user_id == user_id).first()
    if not prefs:
        raise HTTPException(status_code=400, detail="User preferences not found")

    if not prefs.auto_apply_enabled:
        raise HTTPException(status_code=400, detail="Auto apply is disabled for this user")

    matches = (
        db.query(MatchScore)
        .filter(MatchScore.user_id == user_id)
        .filter(MatchScore.final_score >= prefs.minimum_fit_score)
        .order_by(MatchScore.final_score.desc())
        .limit(prefs.daily_application_limit)
        .all()
    )

    queued_ids: list[int] = []
    for match in matches:
        existing = (
            db.query(Application)
            .filter(Application.user_id == user_id, Application.job_id == match.job_id)
            .first()
        )
        if existing:
            continue

        app = Application(
            user_id=user_id,
            job_id=match.job_id,
            status=ApplicationStatus.QUEUED.value,
            mode="automatic",
            notes=f"Queued by AI with fit score {match.final_score:.1f}%",
        )
        db.add(app)
        db.flush()
        queued_ids.append(app.id)

    db.commit()
    for app_id in queued_ids:
        enqueue_application_id(app_id)

    return AutoApplyQueueResponse(queued_count=len(queued_ids), application_ids=queued_ids)


@router.get("/dashboard", response_model=DashboardSummary)
def dashboard(
    db: Session = Depends(get_db),
    current_user: UserProfile = Depends(get_current_user),
) -> DashboardSummary:
    user_id = current_user.id
    total = db.query(func.count(Application.id)).filter(Application.user_id == user_id).scalar() or 0

    def count_status(status: str) -> int:
        return (
            db.query(func.count(Application.id))
            .filter(Application.user_id == user_id, Application.status == status)
            .scalar()
            or 0
        )

    queued = count_status(ApplicationStatus.QUEUED.value)
    submitted = count_status(ApplicationStatus.SUBMITTED.value)
    rejected = count_status(ApplicationStatus.REJECTED.value)
    interview = count_status(ApplicationStatus.INTERVIEW.value)
    offer = count_status(ApplicationStatus.OFFER.value)
    failed = count_status(ApplicationStatus.FAILED.value)

    response_rate = round(((interview + offer) / total) * 100, 2) if total else 0.0
    interview_rate = round((interview / total) * 100, 2) if total else 0.0
    offer_rate = round((offer / total) * 100, 2) if total else 0.0

    return DashboardSummary(
        total=total,
        queued=queued,
        submitted=submitted,
        rejected=rejected,
        interview=interview,
        offer=offer,
        failed=failed,
        response_rate=response_rate,
        interview_rate=interview_rate,
        offer_rate=offer_rate,
    )
