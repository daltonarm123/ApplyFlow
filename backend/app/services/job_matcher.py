"""
AI Job Matching / Scoring Service

Scores how well a resume matches a job posting using
a weighted multi-factor approach and optional embedding similarity.
"""
from __future__ import annotations

import math
import logging
from typing import Any

logger = logging.getLogger(__name__)

# Weight configuration (must sum to 1.0)
WEIGHTS = {
    "skills": 0.40,
    "experience": 0.30,
    "location": 0.15,
    "salary": 0.15,
}


def _cosine_similarity(a: list[float], b: list[float]) -> float:
    """Compute cosine similarity between two vectors."""
    if not a or not b or len(a) != len(b):
        return 0.0
    dot = sum(x * y for x, y in zip(a, b))
    norm_a = math.sqrt(sum(x * x for x in a))
    norm_b = math.sqrt(sum(x * x for x in b))
    if norm_a == 0 or norm_b == 0:
        return 0.0
    return dot / (norm_a * norm_b)


def _skill_score(resume_skills: list[str], job_skills: list[str]) -> float:
    """
    Percentage of required job skills present in resume (0-100).
    Case-insensitive partial match.
    """
    if not job_skills:
        return 70.0  # neutral when job has no listed requirements
    if not resume_skills:
        return 0.0

    resume_lower = {s.lower() for s in resume_skills}
    matched = 0
    for skill in job_skills:
        skill_lower = skill.lower()
        if any(skill_lower in r or r in skill_lower for r in resume_lower):
            matched += 1
    return round((matched / len(job_skills)) * 100, 1)


def _experience_score(resume_level: str | None, job_level: str | None) -> float:
    """Score experience level compatibility (0-100)."""
    level_rank = {"entry": 1, "mid": 2, "senior": 3}
    resume_rank = level_rank.get((resume_level or "entry").lower(), 1)
    job_rank = level_rank.get((job_level or "entry").lower(), 1)

    diff = resume_rank - job_rank
    if diff >= 0:
        # Overqualified or exact match — still a strong fit
        return 100.0 if diff == 0 else 80.0
    # Under-qualified
    return max(0.0, 100.0 - abs(diff) * 40)


def _location_score(
    resume_preferred: list[str] | None,
    job_location: str | None,
    job_type: str | None,
) -> float:
    """Score location compatibility (0-100)."""
    # Remote jobs are always a match
    if job_type and "remote" in job_type.lower():
        return 100.0
    if not resume_preferred or not job_location:
        return 70.0  # neutral when no preference expressed
    job_loc_lower = job_location.lower()
    for pref in resume_preferred:
        if pref.lower() in job_loc_lower or job_loc_lower in pref.lower():
            return 100.0
    return 30.0


def _salary_score(
    preferred_min: float | None,
    preferred_max: float | None,
    job_min: float | None,
    job_max: float | None,
) -> float:
    """Score salary fit (0-100). Returns neutral 70 when data missing."""
    if not job_min and not job_max:
        return 70.0
    if not preferred_min and not preferred_max:
        return 70.0

    # Use midpoints for comparison
    pref_mid = ((preferred_min or 0) + (preferred_max or preferred_min or 0)) / 2
    job_mid = ((job_min or 0) + (job_max or job_min or 0)) / 2

    if pref_mid == 0 or job_mid == 0:
        return 70.0

    ratio = job_mid / pref_mid
    if ratio >= 1.0:
        return 100.0
    if ratio >= 0.8:
        return 80.0
    if ratio >= 0.6:
        return 50.0
    return 20.0


def score_job_match(
    resume: dict[str, Any],
    job: dict[str, Any],
    user_prefs: dict[str, Any] | None = None,
    resume_embedding: list[float] | None = None,
    job_embedding: list[float] | None = None,
) -> dict[str, float]:
    """
    Compute a multi-factor match score between a resume and a job.

    Args:
        resume: parsed resume dict with keys: skills, experience_level
        job: job dict with keys: required_skills, experience_level,
             location, job_type, salary_min, salary_max
        user_prefs: dict with keys: preferred_locations (list),
                    preferred_salary_min, preferred_salary_max
        resume_embedding: optional embedding vector for semantic similarity
        job_embedding: optional embedding vector for semantic similarity

    Returns:
        dict with overall match_score and per-category scores (all 0-100)
    """
    prefs = user_prefs or {}

    # Parse preferred locations
    preferred_locations = prefs.get("preferred_locations")
    if isinstance(preferred_locations, str):
        import json as _json
        try:
            preferred_locations = _json.loads(preferred_locations)
        except Exception:
            preferred_locations = [preferred_locations] if preferred_locations else None

    skill_s = _skill_score(
        resume.get("skills") or [],
        job.get("required_skills") or [],
    )
    exp_s = _experience_score(
        resume.get("experience_level"),
        job.get("experience_level"),
    )
    loc_s = _location_score(
        preferred_locations,
        job.get("location"),
        job.get("job_type"),
    )
    sal_s = _salary_score(
        float(prefs.get("preferred_salary_min") or 0) or None,
        float(prefs.get("preferred_salary_max") or 0) or None,
        job.get("salary_min"),
        job.get("salary_max"),
    )

    # Weighted overall score
    overall = (
        skill_s * WEIGHTS["skills"]
        + exp_s * WEIGHTS["experience"]
        + loc_s * WEIGHTS["location"]
        + sal_s * WEIGHTS["salary"]
    )

    # Optionally blend with semantic similarity from embeddings
    if resume_embedding and job_embedding:
        semantic = _cosine_similarity(resume_embedding, job_embedding)
        semantic_pct = semantic * 100
        # 70% weighted + 30% semantic blend
        overall = overall * 0.7 + semantic_pct * 0.3

    return {
        "match_score": round(overall, 1),
        "skill_score": skill_s,
        "experience_score": exp_s,
        "location_score": loc_s,
        "salary_score": sal_s,
    }
