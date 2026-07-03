import uuid
from datetime import datetime

from sqlalchemy import Column, DateTime, ForeignKey, String, Text
from sqlalchemy.dialects.postgresql import JSON, UUID
from sqlalchemy.orm import relationship

from app.database import Base


class Resume(Base):
    __tablename__ = "resumes"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    user_id = Column(UUID(as_uuid=True), ForeignKey("users.id"), nullable=False)
    file_name = Column(String, nullable=False)
    file_path = Column(String, nullable=False)
    raw_text = Column(Text, nullable=True)
    is_active = Column(String, default=True)
    created_at = Column(DateTime, default=datetime.utcnow)

    # AI-parsed fields (stored as JSON)
    skills = Column(JSON, nullable=True)          # list of skill strings
    experience = Column(JSON, nullable=True)      # list of experience objects
    education = Column(JSON, nullable=True)       # list of education objects
    projects = Column(JSON, nullable=True)        # list of project objects
    certifications = Column(JSON, nullable=True)  # list of certification strings
    summary = Column(Text, nullable=True)
    experience_level = Column(String, nullable=True)  # entry/mid/senior
    embedding = Column(JSON, nullable=True)       # vector embedding as list of floats

    # Relationships
    user = relationship("User", back_populates="resumes")
