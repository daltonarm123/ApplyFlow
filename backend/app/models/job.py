import uuid
from datetime import datetime

from sqlalchemy import Column, DateTime, Float, String, Text
from sqlalchemy.dialects.postgresql import JSON, UUID
from sqlalchemy.orm import relationship

from app.database import Base


class Job(Base):
    __tablename__ = "jobs"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    external_id = Column(String, nullable=True, index=True)  # ID from source platform
    source = Column(String, nullable=False)  # e.g. "adzuna", "jsearch", "manual"

    title = Column(String, nullable=False)
    company = Column(String, nullable=False)
    location = Column(String, nullable=True)
    job_type = Column(String, nullable=True)  # remote/hybrid/onsite/internship/full-time/part-time
    description = Column(Text, nullable=True)
    requirements = Column(Text, nullable=True)
    salary_min = Column(Float, nullable=True)
    salary_max = Column(Float, nullable=True)
    salary_currency = Column(String, default="USD")
    apply_url = Column(String, nullable=True)
    posted_at = Column(DateTime, nullable=True)
    expires_at = Column(DateTime, nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow)

    # Extracted tags
    required_skills = Column(JSON, nullable=True)  # list of skill strings
    experience_level = Column(String, nullable=True)

    # Embedding for semantic matching
    embedding = Column(JSON, nullable=True)

    # Relationships
    applications = relationship("Application", back_populates="job")
