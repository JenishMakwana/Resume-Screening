"""
main.py
────────
Simple FastAPI app — single file, no routers.
Run with:  uvicorn main:app --reload --port 8000

3 endpoints for n8n pipeline:
  STEP 1 → POST /api/extract-text   — PDF binary in, Docling text out
  STEP 2 → POST /api/score-resume   — text + JD in, full scored result out
  STEP 3 → (n8n Code node ranks)    — no endpoint needed

  ORIGINAL → POST /api/rank         — kept for direct Streamlit use (file upload)
"""

import os
import logging
import tempfile
from pathlib import Path
from datetime import datetime
from typing import List

from fastapi import FastAPI, File, Form, UploadFile, HTTPException
from fastapi.middleware.cors import CORSMiddleware

from backend.jd     import extract_jd_profile
from backend.parser import parse_with_docling
from backend.score  import calculate_match
from backend.llm    import compare_with_agent, Report

# ─────────────────────────────────────────────
# LOGGING
# ─────────────────────────────────────────────
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


# ─────────────────────────────────────────────
# APP
# ─────────────────────────────────────────────
app = FastAPI(title="AI Resume Ranker API", version="1.0.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)


# ─────────────────────────────────────────────
# HELPER
# ─────────────────────────────────────────────
async def save_temp(file: UploadFile) -> str:
    suffix = Path(file.filename).suffix or ".pdf"
    with tempfile.NamedTemporaryFile(delete=False, suffix=suffix) as tmp:
        tmp.write(await file.read())
        return tmp.name


# ─────────────────────────────────────────────
# GET /health
# ─────────────────────────────────────────────
@app.get("/health")
async def health():
    return {"status": "ok", "timestamp": datetime.utcnow().isoformat()}


# ─────────────────────────────────────────────
# N8N STEP 1 — POST /api/extract-text
# n8n sends PDF binary → Docling extracts text → returns text
# ─────────────────────────────────────────────
@app.post("/api/extract-text")
async def extract_text(file: UploadFile = File(...)):
    """
    n8n sends the raw PDF/DOCX binary downloaded from Google Drive.
    Docling extracts clean text — same as original pipeline.

    n8n HTTP Request node settings:
      - Body Type : Form-Data (Multipart)
      - Field Name: file
      - Field Type: n8n Binary File
      - Value     : {{ $binary.data }}

    Returns:
      { "text": "...extracted resume text...", "filename": "john.pdf" }
    """
    tmp_path = None
    try:
        tmp_path = await save_temp(file)
        text     = parse_with_docling(tmp_path)
        return {"text": text, "filename": file.filename}

    except Exception as e:
        logger.error(f"Docling extraction failed for {file.filename}: {e}")
        raise HTTPException(status_code=500, detail=str(e))

    finally:
        if tmp_path and os.path.exists(tmp_path):
            os.remove(tmp_path)


# ─────────────────────────────────────────────
# N8N STEP 2 — POST /api/score-resume
# n8n sends Docling text + JD fields → returns scored candidate
# ─────────────────────────────────────────────
@app.post("/api/score-resume")
async def score_resume(data: dict):
    """
    Receives Docling-extracted resume text + JD fields from n8n.
    Runs calculate_match() + compare_with_agent() — same as original.
    Returns a single scored candidate (rank assigned later by n8n Code node).

    Expected JSON body from n8n:
    {
        "resume_text":      "{{ $json.text }}",
        "filename":         "{{ $('Loop Over Items').item.json.name }}",
        "job_title":        "{{ $('Webhook').item.json.body.job_title }}",
        "job_description":  "{{ $('Webhook').item.json.body.job_description }}",
        "required_skills":  "{{ $('Webhook').item.json.body.required_skills }}",
        "preferred_skills": "{{ $('Webhook').item.json.body.preferred_skills }}",
        "min_experience":   "{{ $('Webhook').item.json.body.min_experience }}",
        "education":        "{{ $('Webhook').item.json.body.education }}"
    }
    """
    resume_text      = data.get("resume_text", "")
    filename         = data.get("filename", "resume.pdf")
    job_title        = data.get("job_title", "")
    job_description  = data.get("job_description", "")
    required_skills  = data.get("required_skills", "")
    preferred_skills = data.get("preferred_skills", "")
    min_experience   = int(data.get("min_experience", 0))
    education_raw    = data.get("education", "")

    if not job_title or not required_skills:
        raise HTTPException(status_code=422, detail="job_title and required_skills are required.")
    if not resume_text:
        raise HTTPException(status_code=422, detail="resume_text is empty — check /api/extract-text step.")

    education_list = [e.strip() for e in education_raw.split(",") if e.strip()]

    jd_profile = extract_jd_profile(
        job_title        = job_title,
        job_description  = job_description,
        required_skills  = required_skills,
        preferred_skills = preferred_skills,
        min_experience   = min_experience,
        education        = education_list,
    )

    try:
        score  = calculate_match(jd_profile, resume_text)
        report = compare_with_agent(jd_profile, resume_text)
    except Exception as e:
        logger.error(f"Scoring failed for {filename}: {e}")
        raise HTTPException(status_code=500, detail=str(e))

    return {
        "filename":                  filename,
        "name":                      report.name,
        "email":                     report.email,
        "phone":                     report.phone,
        "fit_category":              report.fit_category,
        "matched_skills":            report.matched_skills,
        "missing_required_skills":   report.missing_required_skills,
        "key_strengths":             report.key_strengths,
        "recruiter_insight":         report.recruiter_insight,
        "experience_summary": {
            "required_experience":       report.experience_summary.required_experience,
            "relevant_experience_found": report.experience_summary.relevant_experience_found,
            "experience_status":         report.experience_summary.experience_status,
        },
        "skill_breakdown": {
            "required_skills_match_percent":  report.skill_breakdown.required_skills_match_percent,
            "preferred_skills_match_percent": report.skill_breakdown.preferred_skills_match_percent,
        },
        "score_breakdown": {
            "required_pct":      score["required_pct"],
            "preferred_pct":     score["preferred_pct"],
            "degree_score":      score["Degree_Score"],
            "final_score":       score["final_score"],
            "matched_required":  score["matched_required"],
            "matched_preferred": score["matched_preferred"],
            "missing_required":  score["missing_required"],
            "missing_preferred": score["missing_preferred"],
            "matched_education": score["matched_education"],
            "match_method":      score["match_method"],
        },
        "rank": 0,   # assigned by n8n Code node after all resumes are processed
    }


# ─────────────────────────────────────────────
# ORIGINAL — POST /api/rank  (direct file upload)
# kept for direct Streamlit use without n8n
# ─────────────────────────────────────────────
@app.post("/api/rank")
async def rank_candidates(
    job_title:        str              = Form(...),
    job_description:  str              = Form(""),
    required_skills:  str              = Form(...),
    preferred_skills: str              = Form(""),
    min_experience:   int              = Form(0),
    education:        str              = Form(""),
    resumes:          List[UploadFile] = File(...),
):
    education_list = [e.strip() for e in education.split(",") if e.strip()]

    jd_profile = extract_jd_profile(
        job_title        = job_title,
        job_description  = job_description,
        required_skills  = required_skills,
        preferred_skills = preferred_skills,
        min_experience   = min_experience,
        education        = education_list,
    )

    candidates = []
    errors     = []

    for file in resumes:
        tmp_path = None
        try:
            tmp_path    = await save_temp(file)
            parsed_text = parse_with_docling(tmp_path)
            score       = calculate_match(jd_profile, parsed_text)
            report      = compare_with_agent(jd_profile, parsed_text)

            candidates.append({
                "filename":                  file.filename,
                "name":                      report.name,
                "email":                     report.email,
                "phone":                     report.phone,
                "fit_category":              report.fit_category,
                "matched_skills":            report.matched_skills,
                "missing_required_skills":   report.missing_required_skills,
                "key_strengths":             report.key_strengths,
                "recruiter_insight":         report.recruiter_insight,
                "experience_summary": {
                    "required_experience":       report.experience_summary.required_experience,
                    "relevant_experience_found": report.experience_summary.relevant_experience_found,
                    "experience_status":         report.experience_summary.experience_status,
                },
                "skill_breakdown": {
                    "required_skills_match_percent":  report.skill_breakdown.required_skills_match_percent,
                    "preferred_skills_match_percent": report.skill_breakdown.preferred_skills_match_percent,
                },
                "score_breakdown": {
                    "required_pct":      score["required_pct"],
                    "preferred_pct":     score["preferred_pct"],
                    "degree_score":      score["Degree_Score"],
                    "final_score":       score["final_score"],
                    "matched_required":  score["matched_required"],
                    "matched_preferred": score["matched_preferred"],
                    "missing_required":  score["missing_required"],
                    "missing_preferred": score["missing_preferred"],
                    "matched_education": score["matched_education"],
                    "match_method":      score["match_method"],
                },
                "rank": 0,
            })

        except Exception as e:
            logger.error(f"Failed: {file.filename}: {e}")
            errors.append({"filename": file.filename, "error": str(e)})

        finally:
            if tmp_path and os.path.exists(tmp_path):
                os.remove(tmp_path)

    if not candidates:
        raise HTTPException(status_code=500, detail=f"All resumes failed. Errors: {errors}")

    candidates.sort(key=lambda c: c["score_breakdown"]["final_score"], reverse=True)
    for i, c in enumerate(candidates, 1):
        c["rank"] = i

    return {"job_title": job_title, "total": len(candidates), "candidates": candidates}