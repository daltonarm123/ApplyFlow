from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from ..database import get_db
from ..models import ResumeProfile, UserProfile
from ..resume_parser import parse_resume
from ..schemas import ResumeOut, ResumeUpload
from ..security import get_current_user

router = APIRouter(prefix="/resume", tags=["resume"])


@router.post("/parse", response_model=ResumeOut)
def upload_and_parse_resume(
    payload: ResumeUpload,
    db: Session = Depends(get_db),
    current_user: UserProfile = Depends(get_current_user),
) -> ResumeProfile:
    user_id = current_user.id

    parsed = parse_resume(payload.raw_text)

    resume = db.query(ResumeProfile).filter(ResumeProfile.user_id == user_id).first()
    if not resume:
        resume = ResumeProfile(user_id=user_id, raw_text=payload.raw_text)
        db.add(resume)

    resume.raw_text = payload.raw_text
    resume.extracted_skills = parsed["extracted_skills"]
    resume.years_experience = parsed["years_experience"]
    resume.education = parsed["education"]
    resume.certifications = parsed["certifications"]

    db.commit()
    db.refresh(resume)
    return resume
