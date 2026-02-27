import re
from typing import List
# ── Only needed for the free-text Job Description box ────────────────────────

def parse_skills_from_ui(skills_string: str) -> list:
    """
    Parses "Python,FastAPI,SQL" or "Python, FastAPI, SQL"
    → ["python", "fastapi", "sql"]
    """
    if not skills_string or not skills_string.strip():
        return []
    
    raw = re.split(r'[,;]+', skills_string)
    return list(dict.fromkeys(
        s.strip().lower() for s in raw if s.strip()
    ))


def extract_location(jd_text: str) -> str:
    """Extract location from free-text JD box only."""
    if not jd_text:
        return "Not Specified"
    text_lower = jd_text.lower()
    if "remote" in text_lower:
        return "Remote"
    elif "onsite" in text_lower or "on-site" in text_lower:
        return "Onsite"
    elif "hybrid" in text_lower:
        return "Hybrid"
    return "Not Specified"


def extract_duration(jd_text: str) -> int | None:
    """Extract duration in months from free-text JD box only."""
    if not jd_text:
        return None
    match = re.search(r'(\d+)\s*months?', jd_text, re.IGNORECASE)
    return int(match.group(1)) if match else None


# ── Master function — reads directly from your UI fields ─────────────────────

def extract_jd_profile(
    job_title:        str,    # ← your Job Title input field
    job_description:  str,    # ← your Job Description textarea
    required_skills:  str,    # ← your Required Skills field  e.g. "Python,FastAPI,SQL"
    preferred_skills: str,    # ← your Preferred Skills field e.g. "Tensorflow,PyTorch"
    min_experience:   int,    # ← your Min Experience field   e.g. 2
    education:        str,    # ← your Education dropdown     e.g. "B.E"
) -> dict:
    """
    Builds a clean JD profile from your UI form fields.
    No text parsing needed for structured fields.
    Only the free-text Job Description box is parsed for location/duration.
    """

    profile = {
        # ── Direct from UI fields (no parsing needed) ──────────────────────
        "job_title":              job_title.strip(),
        "min_experience_years":   min_experience,
        "education_requirement":  education,

        # ── Parsed from comma-separated UI fields ──────────────────────────
        "required_skills":        parse_skills_from_ui(required_skills),
        "preferred_skills":       parse_skills_from_ui(preferred_skills),

        # ── Extracted from free-text JD box ────────────────────────────────
        "location":               extract_location(job_description),
        "duration_months":        extract_duration(job_description),

        # ── Stored for reference ───────────────────────────────────────────
        "raw_jd":                 job_description,
    }

    return profile