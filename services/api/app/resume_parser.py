import re

KNOWN_SKILLS = {
    "python",
    "fastapi",
    "postgresql",
    "react",
    "typescript",
    "javascript",
    "docker",
    "aws",
    "kubernetes",
    "sql",
    "machine learning",
    "llm",
}


EDUCATION_KEYWORDS = ["b.s", "bachelor", "m.s", "master", "phd", "university"]
CERT_KEYWORDS = ["certified", "certificate", "aws", "gcp", "azure"]


def parse_resume(raw_text: str) -> dict[str, list[str] | float]:
    text = raw_text.lower()

    extracted_skills = sorted({skill for skill in KNOWN_SKILLS if skill in text})

    years_experience = 0.0
    year_matches = re.findall(r"(\d+)\+?\s+years", text)
    if year_matches:
        years_experience = float(max(int(y) for y in year_matches))

    lines = [line.strip() for line in raw_text.splitlines() if line.strip()]
    education = [line for line in lines if any(k in line.lower() for k in EDUCATION_KEYWORDS)]
    certifications = [line for line in lines if any(k in line.lower() for k in CERT_KEYWORDS)]

    return {
        "extracted_skills": extracted_skills,
        "years_experience": years_experience,
        "education": education,
        "certifications": certifications,
    }
