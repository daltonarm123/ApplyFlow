import uuid
from datetime import datetime

from sqlalchemy import Column, DateTime, Float, ForeignKey, String, Text
from sqlalchemy.dialects.postgresql import JSON, UUID
from sqlalchemy.orm import relationship

from app.database import Base


class Application(Base):
    __tablename__ = "applications"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    user_id = Column(UUID(as_uuid=True), ForeignKey("users.id"), nullable=False)
    job_id = Column(UUID(as_uuid=True), ForeignKey("jobs.id"), nullable=False)
    resume_id = Column(UUID(as_uuid=True), ForeignKey("resumes.id"), nullable=True)

    # AI match scoring breakdown
    match_score = Column(Float, nullable=True)         # overall 0-100
    skill_score = Column(Float, nullable=True)         # 0-100
    experience_score = Column(Float, nullable=True)    # 0-100
    location_score = Column(Float, nullable=True)      # 0-100
    salary_score = Column(Float, nullable=True)        # 0-100
    score_breakdown = Column(JSON, nullable=True)      # detailed breakdown dict

    # Application status
    status = Column(String, default="queued")  # queued/applied/rejected/interview/offer/withdrawn
    applied_at = Column(DateTime, nullable=True)
    notes = Column(Text, nullable=True)
    cover_letter = Column(Text, nullable=True)

    # Auto-apply
    auto_applied = Column(String, default=False)

    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    # Relationships
    user = relationship("User", back_populates="applications")
    job = relationship("Job", back_populates="applications")
