"""
api/routers/rank.py
────────────────────
POST /rank  — Accepts JD fields + multiple resume files,
              returns ranked list of CandidateResultResponse.
"""

import os
import json
import logging
from typing import List

from fastapi import APIRouter, File, Form, UploadFile, HTTPException, status
from fastapi.responses import JSONResponse

from api.schemas import (
    CandidateResultResponse,
    ExperienceSummaryResponse,
    SkillBreakdownResponse,
    ScoreBreakdownResponse,
    RankResponse,
    ErrorResponse,
)
from api.dependencies import save_upload_to_temp
from backend.jd import extract_jd_profile
from backend.parser import parse_with_docling
from backend.score import calculate_match
from backend.llm import compare_with_agent, Report

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/rank", tags=["Ranking"])


# ─────────────────────────────────────────────────────────────
# POST /rank
# ─────────────────────────────────────────────────────────────

@router.post(
    "",
    response_model=RankResponse,
    summary="Rank Candidates",
    description="""
Upload one or more resume files along with a Job Description.
Returns a ranked list of candidates with match scores, skill analysis,
experience comparison, and AI-generated recruiter insights.

**Form fields:**
- `job_title` (required)
- `required_skills` (required, comma-separated)
- `job_description`, `preferred_skills`, `min_experience`, `education` (optional)

**Files:**
- `resumes` — one or more PDF / DOCX / TXT files
""",
)
async def rank_candidates(
    # ── JD Form Fields ──────────────────────────────────────
    job_title:        str        = Form(...,  description="Job title"),
    job_description:  str        = Form("",   description="Full job description text"),
    required_skills:  str        = Form(...,  description="Comma-separated required skills"),
    preferred_skills: str        = Form("",   description="Comma-separated preferred skills"),
    min_experience:   int        = Form(0,    description="Minimum years of experience"),
    education:        str        = Form("",   description="Comma-separated education levels e.g. B.Tech,M.Tech"),

    # ── Resume Files ─────────────────────────────────────────
    resumes: List[UploadFile]    = File(...,  description="One or more resume files (PDF/DOCX/TXT)"),
):
    # ── Validate ─────────────────────────────────────────────
    if not job_title.strip():
        raise HTTPException(status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
                            detail="job_title is required.")
    if not required_skills.strip():
        raise HTTPException(status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
                            detail="required_skills is required.")
    if not resumes:
        raise HTTPException(status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
                            detail="At least one resume file is required.")

    # ── Build JD Profile ─────────────────────────────────────
    education_list = [e.strip() for e in education.split(",") if e.strip()] if education else []

    jd_profile = extract_jd_profile(
        job_title        = job_title,
        job_description  = job_description,
        required_skills  = required_skills,
        preferred_skills = preferred_skills,
        min_experience   = min_experience,
        education        = education_list,
    )

    # ── Process Each Resume ───────────────────────────────────
    candidates: list[CandidateResultResponse] = []
    errors:     list[dict]                    = []
    

    for file in resumes:
        tmp_path = None
        try:
            # 1. Save to temp file
            tmp_path = await save_upload_to_temp(file)

            # 2. Parse resume text
            parsed_text = parse_with_docling(tmp_path)

            # 3. Calculate skill/education match scores
            score: dict = calculate_match(jd_profile, parsed_text)

            # 4. LLM analysis → structured Report
            report: Report = compare_with_agent(jd_profile, parsed_text)

            # 5. Build response object
            candidates.append(
                CandidateResultResponse(
                    filename             = file.filename,
                    name                 = report.name,
                    email                = report.email,
                    phone                = report.phone,
                    overall_match_score  = report.overall_match_score,
                    fit_category         = report.fit_category,
                    matched_skills       = report.matched_skills,
                    missing_required_skills = report.missing_required_skills,
                    key_strengths        = report.key_strengths,
                    recruiter_insight    = report.recruiter_insight,

                    experience_summary = ExperienceSummaryResponse(
                        required_experience       = report.experience_summary.required_experience,
                        relevant_experience_found = report.experience_summary.relevant_experience_found,
                        experience_status         = report.experience_summary.experience_status,
                    ),
                    skill_breakdown = SkillBreakdownResponse(
                        required_skills_match_percent  = report.skill_breakdown.required_skills_match_percent,
                        preferred_skills_match_percent = report.skill_breakdown.preferred_skills_match_percent,
                    ),
                    score_breakdown = ScoreBreakdownResponse(
                        required_pct      = score["required_pct"],
                        preferred_pct     = score["preferred_pct"],
                        degree_score      = score["Degree_Score"],
                        final_score       = score["final_score"],
                        matched_required  = score["matched_required"],
                        matched_preferred = score["matched_preferred"],
                        missing_required  = score["missing_required"],
                        missing_preferred = score["missing_preferred"],
                        matched_education = score["matched_education"],
                        match_method      = score["match_method"],
                    ),
                )
            )

        except Exception as exc:
            logger.error(f"Failed to process {file.filename}: {exc}", exc_info=True)
            errors.append({"filename": file.filename, "error": str(exc)})

        finally:
            if tmp_path and os.path.exists(tmp_path):
                os.remove(tmp_path)

    if not candidates:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"All resumes failed to process. Errors: {json.dumps(errors)}",
        )

    # ── Sort by final_score descending ────────────────────────
    candidates.sort(key=lambda c: c.score_breakdown.final_score, reverse=True)
    for i, c in enumerate(candidates, 1):
        c.rank = i

    # ── Return ────────────────────────────────────────────────
    response = RankResponse(
        job_title  = job_title,
        total      = len(candidates),
        candidates = candidates,
    )

    

    # Include partial errors as a header if any resumes failed
    if errors:
        logger.warning(f"Partial failures: {errors}")

    return response
