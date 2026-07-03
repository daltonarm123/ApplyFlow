"""
Job Aggregator Service

Fetches job listings from external APIs (Adzuna, JSearch via RapidAPI)
and normalises them into the internal Job schema.
"""
from __future__ import annotations

import logging
from datetime import datetime
from typing import Any

import httpx

from app.config import settings

logger = logging.getLogger(__name__)

ADZUNA_BASE = "https://api.adzuna.com/v1/api/jobs"
JSEARCH_BASE = "https://jsearch.p.rapidapi.com/search"


def _parse_date(date_str: str | None) -> datetime | None:
    if not date_str:
        return None
    for fmt in ("%Y-%m-%dT%H:%M:%SZ", "%Y-%m-%d"):
        try:
            return datetime.strptime(date_str, fmt)
        except ValueError:
            continue
    return None


async def fetch_adzuna_jobs(
    query: str,
    location: str = "",
    results_per_page: int = 20,
    page: int = 1,
) -> list[dict[str, Any]]:
    """Fetch jobs from Adzuna API and return normalised dicts."""
    if not settings.ADZUNA_APP_ID or not settings.ADZUNA_API_KEY:
        logger.debug("Adzuna credentials not configured — skipping")
        return []

    params = {
        "app_id": settings.ADZUNA_APP_ID,
        "app_key": settings.ADZUNA_API_KEY,
        "results_per_page": results_per_page,
        "page": page,
        "what": query,
        "where": location,
        "content-type": "application/json",
    }

    async with httpx.AsyncClient(timeout=15.0) as client:
        try:
            resp = await client.get(f"{ADZUNA_BASE}/us/search/{page}", params=params)
            resp.raise_for_status()
            data = resp.json()
        except Exception as exc:
            logger.error("Adzuna fetch failed: %s", exc)
            return []

    results = []
    for item in data.get("results", []):
        salary_min = item.get("salary_min")
        salary_max = item.get("salary_max")
        results.append(
            {
                "external_id": item.get("id"),
                "source": "adzuna",
                "title": item.get("title", ""),
                "company": item.get("company", {}).get("display_name", "Unknown"),
                "location": item.get("location", {}).get("display_name", ""),
                "description": item.get("description", ""),
                "apply_url": item.get("redirect_url", ""),
                "posted_at": _parse_date(item.get("created")),
                "salary_min": float(salary_min) if salary_min else None,
                "salary_max": float(salary_max) if salary_max else None,
                "job_type": _detect_job_type(item.get("contract_time", ""), item.get("title", "")),
                "required_skills": [],
                "experience_level": None,
            }
        )
    return results


async def fetch_jsearch_jobs(
    query: str,
    location: str = "United States",
    num_pages: int = 1,
) -> list[dict[str, Any]]:
    """Fetch jobs from JSearch (RapidAPI) and return normalised dicts."""
    if not settings.JSEARCH_API_KEY:
        logger.debug("JSearch credentials not configured — skipping")
        return []

    headers = {
        "X-RapidAPI-Key": settings.JSEARCH_API_KEY,
        "X-RapidAPI-Host": "jsearch.p.rapidapi.com",
    }
    params = {
        "query": f"{query} in {location}",
        "page": "1",
        "num_pages": str(num_pages),
    }

    async with httpx.AsyncClient(timeout=15.0) as client:
        try:
            resp = await client.get(JSEARCH_BASE, headers=headers, params=params)
            resp.raise_for_status()
            data = resp.json()
        except Exception as exc:
            logger.error("JSearch fetch failed: %s", exc)
            return []

    results = []
    for item in data.get("data", []):
        results.append(
            {
                "external_id": item.get("job_id"),
                "source": "jsearch",
                "title": item.get("job_title", ""),
                "company": item.get("employer_name", "Unknown"),
                "location": f"{item.get('job_city', '')}, {item.get('job_country', '')}".strip(", "),
                "description": item.get("job_description", ""),
                "apply_url": item.get("job_apply_link", ""),
                "posted_at": _parse_date(item.get("job_posted_at_datetime_utc")),
                "salary_min": item.get("job_min_salary"),
                "salary_max": item.get("job_max_salary"),
                "job_type": _detect_job_type(
                    item.get("job_employment_type", ""),
                    item.get("job_title", ""),
                ),
                "required_skills": item.get("job_required_skills") or [],
                "experience_level": _map_experience(item.get("job_required_experience", {})),
            }
        )
    return results


def _detect_job_type(contract_time: str, title: str) -> str:
    """Infer job type from contract and title strings."""
    combined = f"{contract_time} {title}".lower()
    if "intern" in combined:
        return "internship"
    if "remote" in combined:
        return "remote"
    if "hybrid" in combined:
        return "hybrid"
    if "part" in combined and "time" in combined:
        return "part-time"
    return "full-time"


def _map_experience(exp_obj: dict[str, Any]) -> str | None:
    if not exp_obj:
        return None
    years = exp_obj.get("required_experience_in_months", 0) or 0
    if years <= 12:
        return "entry"
    if years <= 48:
        return "mid"
    return "senior"


async def aggregate_jobs(
    query: str,
    location: str = "",
    limit: int = 20,
) -> list[dict[str, Any]]:
    """Fetch from all configured sources and deduplicate by external_id."""
    adzuna = await fetch_adzuna_jobs(query, location, results_per_page=limit)
    jsearch = await fetch_jsearch_jobs(query, location)
    combined = adzuna + jsearch

    seen: set[str] = set()
    unique = []
    for job in combined:
        key = f"{job['source']}:{job['external_id']}"
        if key not in seen:
            seen.add(key)
            unique.append(job)
    return unique[:limit]
