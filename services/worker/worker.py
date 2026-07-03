import os
import time
from datetime import datetime

from redis import Redis
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

from adapters.base import ApplicantPacket
from adapters.factory import get_adapter
from app_models import Application, ApplicationStatus, JobPosting, ResumeProfile, UserProfile

DATABASE_URL = os.getenv("DATABASE_URL", "sqlite:///./applyflow.db")
REDIS_URL = os.getenv("REDIS_URL", "redis://localhost:6379/0")
QUEUE_NAME = os.getenv("QUEUE_NAME", "applyflow:autoapply")
engine = create_engine(
    DATABASE_URL,
    connect_args={"check_same_thread": False} if DATABASE_URL.startswith("sqlite") else {},
)
SessionLocal = sessionmaker(bind=engine)
redis_client = Redis.from_url(REDIS_URL, decode_responses=True)


def _fetch_next_application_id() -> int | None:
    item = redis_client.lpop(QUEUE_NAME)
    if item is None:
        return None
    try:
        return int(item)
    except ValueError:
        return None


def _fallback_queued_from_db(db: sessionmaker) -> int | None:
    queued = (
        db.query(Application)
        .filter(Application.status == ApplicationStatus.QUEUED.value)
        .order_by(Application.id.asc())
        .first()
    )
    if not queued:
        return None
    return queued.id


def _build_applicant_packet(db: sessionmaker, user_id: int) -> ApplicantPacket | None:
    user = db.query(UserProfile).filter(UserProfile.id == user_id).first()
    if not user:
        return None
    resume = db.query(ResumeProfile).filter(ResumeProfile.user_id == user_id).first()
    return ApplicantPacket(
        name=user.name,
        email=user.email,
        resume_text=resume.raw_text if resume else "",
    )


def _process_application(db: sessionmaker, app: Application) -> None:
    job = db.query(JobPosting).filter(JobPosting.id == app.job_id).first()
    if not job:
        app.status = ApplicationStatus.FAILED.value
        app.notes = "Job posting missing"
        return

    applicant = _build_applicant_packet(db, app.user_id)
    if not applicant:
        app.status = ApplicationStatus.FAILED.value
        app.notes = "Applicant profile missing"
        return

    adapter = get_adapter(job.source)
    app.attempt_count += 1
    if adapter is None:
        app.status = ApplicationStatus.NEEDS_REVIEW.value
        app.notes = f"No adapter for source {job.source}"
        return

    result = adapter.submit(job.apply_url, applicant)
    app.notes = result.note
    if result.success:
        app.status = ApplicationStatus.SUBMITTED.value
    else:
        app.status = ApplicationStatus.NEEDS_REVIEW.value


def run_loop() -> None:
    while True:
        db = SessionLocal()
        try:
            app_id = _fetch_next_application_id()
            if app_id is None:
                app_id = _fallback_queued_from_db(db)

            if app_id is None:
                db.close()
                time.sleep(3)
                continue

            app = db.query(Application).filter(Application.id == app_id).first()
            if not app:
                db.close()
                time.sleep(1)
                continue

            if app.status != ApplicationStatus.QUEUED.value:
                db.close()
                time.sleep(1)
                continue

            _process_application(db, app)
            app.notes = f"{app.notes} | processed_at={datetime.utcnow().isoformat()}"

            db.commit()
        finally:
            db.close()

        time.sleep(1)


if __name__ == "__main__":
    run_loop()
