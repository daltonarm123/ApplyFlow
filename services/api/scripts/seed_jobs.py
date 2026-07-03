from app.database import SessionLocal
from app.models import JobPosting

SAMPLE_JOBS = [
    {
        "source": "greenhouse",
        "external_id": "gh-001",
        "title": "Software Engineer Intern",
        "company": "NovaAI",
        "location": "Remote - US",
        "remote_type": "remote",
        "employment_type": "internship",
        "salary_min": 35000,
        "salary_max": 50000,
        "skills_required": ["python", "react", "sql"],
        "years_experience_required": 0,
        "apply_url": "https://jobs.example.com/gh-001",
    },
    {
        "source": "lever",
        "external_id": "lv-202",
        "title": "Backend Engineer",
        "company": "CloudStack",
        "location": "New York, NY",
        "remote_type": "hybrid",
        "employment_type": "full_time",
        "salary_min": 110000,
        "salary_max": 150000,
        "skills_required": ["python", "fastapi", "postgresql", "docker"],
        "years_experience_required": 3,
        "apply_url": "https://jobs.example.com/lv-202",
    },
    {
        "source": "workday",
        "external_id": "wd-887",
        "title": "AI Engineer",
        "company": "VectorForge",
        "location": "Austin, TX",
        "remote_type": "onsite",
        "employment_type": "full_time",
        "salary_min": 130000,
        "salary_max": 180000,
        "skills_required": ["python", "machine learning", "llm", "aws"],
        "years_experience_required": 5,
        "apply_url": "https://jobs.example.com/wd-887",
    },
]


def main() -> None:
    db = SessionLocal()
    try:
        for record in SAMPLE_JOBS:
            existing = (
                db.query(JobPosting)
                .filter(JobPosting.external_id == record["external_id"])
                .first()
            )
            if existing:
                continue
            db.add(JobPosting(**record))
        db.commit()
        print("Seed complete")
    finally:
        db.close()


if __name__ == "__main__":
    main()
