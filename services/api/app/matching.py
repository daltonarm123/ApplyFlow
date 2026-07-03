from .models import JobPosting, ResumeProfile, UserPreferences


WEIGHTS = {
    "technical": 0.40,
    "experience": 0.30,
    "location": 0.15,
    "salary": 0.15,
}


def _normalize_score(value: float) -> float:
    return max(0.0, min(100.0, value))


def score_job(
    resume: ResumeProfile,
    prefs: UserPreferences,
    job: JobPosting,
) -> dict[str, float | str]:
    resume_skills = {skill.lower() for skill in resume.extracted_skills}
    job_skills = {skill.lower() for skill in job.skills_required}

    technical = 0.0
    if job_skills:
        overlap = len(resume_skills.intersection(job_skills))
        technical = _normalize_score((overlap / len(job_skills)) * 100)

    experience_gap = abs((resume.years_experience or 0.0) - (job.years_experience_required or 0.0))
    experience = _normalize_score(100 - (experience_gap * 15))

    location = 60.0
    if job.remote_type in (prefs.remote_types or []):
        location = 100.0
    elif any(loc.lower() in job.location.lower() for loc in (prefs.locations or [])):
        location = 90.0

    salary = 70.0
    if prefs.minimum_salary is not None and job.salary_max is not None:
        salary = 100.0 if job.salary_max >= prefs.minimum_salary else 30.0

    final_score = (
        technical * WEIGHTS["technical"]
        + experience * WEIGHTS["experience"]
        + location * WEIGHTS["location"]
        + salary * WEIGHTS["salary"]
    )

    rationale = (
        f"Skill match {technical:.1f}%, experience fit {experience:.1f}%, "
        f"location fit {location:.1f}%, salary fit {salary:.1f}%."
    )

    return {
        "technical": round(technical, 2),
        "experience": round(experience, 2),
        "location": round(location, 2),
        "salary": round(salary, 2),
        "final": round(final_score, 2),
        "rationale": rationale,
    }
