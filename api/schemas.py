"""
api/schemas.py
──────────────
All Pydantic models used for FastAPI request validation and response serialization.
Keeps the API contract separate from the LLM/backend models.
"""

from pydantic import BaseModel, Field
from typing import Optional


# ─────────────────────────────────────────────────────────────
# REQUEST SCHEMA
# ─────────────────────────────────────────────────────────────

class JDRequest(BaseModel):
    """
    Job Description fields sent from the frontend.
    Resume files are sent as multipart/form-data separately.
    """
    job_title:        str            = Field(...,  description="Job title, e.g. 'AI Engineer'")
    job_description:  str            = Field("",   description="Full free-text job description")
    required_skills:  str            = Field(...,  description="Comma-separated required skills")
    preferred_skills: str            = Field("",   description="Comma-separated preferred skills")
    min_experience:   int            = Field(0,    ge=0, le=30, description="Minimum years of experience")
    education:        list[str]      = Field([],   description="List of accepted education levels")


# ─────────────────────────────────────────────────────────────
# RESPONSE SCHEMAS
# ─────────────────────────────────────────────────────────────

class ExperienceSummaryResponse(BaseModel):
    required_experience:      str
    relevant_experience_found: str
    experience_status:        str


class SkillBreakdownResponse(BaseModel):
    required_skills_match_percent:  str
    preferred_skills_match_percent: str


class ScoreBreakdownResponse(BaseModel):
    """Raw scores from calculate_match()"""
    required_pct:     float
    preferred_pct:    float
    degree_score:     float
    final_score:      float
    matched_required: list[str]
    matched_preferred: list[str]
    missing_required: list[str]
    missing_preferred: list[str]
    matched_education: list[str]
    match_method:      dict[str, str] = {}


class CandidateResultResponse(BaseModel):
    """Full result for a single candidate — returned in the ranked list."""

    # File info
    filename:         str

    # From LLM Report
    name:             str
    email:            str
    phone:            str
    overall_match_score: str
    fit_category:     str
    matched_skills:   list[str]
    missing_required_skills: list[str]
    key_strengths:    list[str]
    experience_summary:  ExperienceSummaryResponse
    skill_breakdown:     SkillBreakdownResponse
    recruiter_insight:   str

    # From calculate_match()
    score_breakdown:  ScoreBreakdownResponse

    # Rank position (set after sorting)
    rank:             int = 0


class RankResponse(BaseModel):
    """Top-level API response for POST /rank"""
    job_title:  str
    total:      int
    candidates: list[CandidateResultResponse]


# ─────────────────────────────────────────────────────────────
# ERROR SCHEMA
# ─────────────────────────────────────────────────────────────

class ErrorResponse(BaseModel):
    detail:   str
    filename: Optional[str] = None
