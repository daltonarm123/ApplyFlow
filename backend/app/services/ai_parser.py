"""
AI Resume Parser Service

Extracts structured information from resume text using OpenAI.
"""
from __future__ import annotations

import json
import logging
from typing import Any

import pdfplumber
from openai import AsyncOpenAI

from app.config import settings

logger = logging.getLogger(__name__)

_client: AsyncOpenAI | None = None


def _get_client() -> AsyncOpenAI:
    global _client
    if _client is None:
        _client = AsyncOpenAI(api_key=settings.OPENAI_API_KEY)
    return _client

PARSE_SYSTEM_PROMPT = """You are an expert resume parser. Extract structured information from the resume text provided.
Return a JSON object with the following keys:
- skills: array of skill strings (programming languages, frameworks, tools, soft skills)
- experience: array of objects with keys: title, company, start_date, end_date, description, is_current
- education: array of objects with keys: degree, institution, field, graduation_year
- projects: array of objects with keys: name, description, technologies (array of strings)
- certifications: array of certification name strings
- summary: a 2-3 sentence professional summary
- experience_level: one of "entry", "mid", "senior" based on years of experience

Return ONLY valid JSON with no extra text or markdown.
"""


def extract_text_from_pdf(file_path: str) -> str:
    """Extract plain text from a PDF file."""
    text_parts = []
    with pdfplumber.open(file_path) as pdf:
        for page in pdf.pages:
            page_text = page.extract_text()
            if page_text:
                text_parts.append(page_text)
    return "\n".join(text_parts)


async def parse_resume_text(raw_text: str) -> dict[str, Any]:
    """Use OpenAI to parse resume text into structured data."""
    if not settings.OPENAI_API_KEY:
        logger.warning("OPENAI_API_KEY not set; returning empty parse result")
        return {}

    try:
        response = await _get_client().chat.completions.create(
            model=settings.OPENAI_MODEL,
            messages=[
                {"role": "system", "content": PARSE_SYSTEM_PROMPT},
                {"role": "user", "content": f"Parse this resume:\n\n{raw_text[:8000]}"},
            ],
            response_format={"type": "json_object"},
            temperature=0.1,
        )
        content = response.choices[0].message.content
        return json.loads(content)
    except Exception as exc:
        logger.error("Resume parse failed: %s", exc)
        return {}


async def get_text_embedding(text: str) -> list[float]:
    """Generate an embedding vector for the given text."""
    if not settings.OPENAI_API_KEY:
        return []
    try:
        response = await _get_client().embeddings.create(
            model=settings.OPENAI_EMBEDDING_MODEL,
            input=text[:8000],
        )
        return response.data[0].embedding
    except Exception as exc:
        logger.error("Embedding generation failed: %s", exc)
        return []
