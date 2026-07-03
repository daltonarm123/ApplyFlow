from datetime import datetime

from pydantic import BaseModel, Field


class UserCreate(BaseModel):
    name: str
    email: str


class AuthRegister(BaseModel):
    name: str
    email: str
    password: str = Field(min_length=8)


class AuthLogin(BaseModel):
    email: str
    password: str


class AuthToken(BaseModel):
    access_token: str
    token_type: str


class UserOut(BaseModel):
    id: int
    name: str
    email: str

    class Config:
        from_attributes = True


class PreferenceCreate(BaseModel):
    desired_titles: list[str] = Field(default_factory=list)
    keywords: list[str] = Field(default_factory=list)
    locations: list[str] = Field(default_factory=list)
    remote_types: list[str] = Field(default_factory=list)
    employment_types: list[str] = Field(default_factory=list)
    minimum_salary: int | None = None
    auto_apply_enabled: bool = False
    minimum_fit_score: float = 80.0
    daily_application_limit: int = 25


class PreferenceOut(PreferenceCreate):
    id: int
    user_id: int

    class Config:
        from_attributes = True


class ResumeUpload(BaseModel):
    raw_text: str


class ResumeOut(BaseModel):
    id: int
    user_id: int
    raw_text: str
    extracted_skills: list[str]
    years_experience: float
    education: list[str]
    certifications: list[str]

    class Config:
        from_attributes = True


class JobIngest(BaseModel):
    source: str
    external_id: str
    title: str
    company: str
    location: str
    remote_type: str
    employment_type: str
    salary_min: int | None = None
    salary_max: int | None = None
    skills_required: list[str] = Field(default_factory=list)
    years_experience_required: float = 0.0
    apply_url: str


class JobOut(JobIngest):
    id: int
    created_at: datetime

    class Config:
        from_attributes = True


class MatchOut(BaseModel):
    job_id: int
    title: str
    company: str
    final_score: float
    technical_score: float
    experience_score: float
    location_score: float
    salary_score: float
    rationale: str


class AutoApplyQueueRequest(BaseModel):
    force: bool = False


class AutoApplyQueueResponse(BaseModel):
    queued_count: int
    application_ids: list[int]


class DashboardSummary(BaseModel):
    total: int
    queued: int
    submitted: int
    rejected: int
    interview: int
    offer: int
    failed: int
    response_rate: float
    interview_rate: float
    offer_rate: float
