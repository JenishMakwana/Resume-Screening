from pydantic import BaseModel, Field
from langchain_google_genai import ChatGoogleGenerativeAI
from dotenv import load_dotenv
import os
from backend.score import calculate_match
import json

# ---------------------------
# Pydantic Model
# ---------------------------

class ExperienceSummary(BaseModel):
    required_experience: str = Field(description="Required experience from JD (e.g., '3 years as AI Engineer')")
    relevant_experience_found: str = Field(description="Relevant experience found in resume (e.g., '2 years as AI Engineer')")
    experience_status: str = Field(description="Met / Gap of X years / No Relevant Experience Found")

class SkillBreakdown(BaseModel):
    required_skills_match_percent: str = Field(description="Percentage of required skills matched (e.g., '75%')")
    preferred_skills_match_percent: str = Field(description="Percentage of preferred skills matched (e.g., '60%')")

class Report(BaseModel):
    """Recruitment screening report for a candidate."""
    
    # Candidate Info
    name: str = Field(description="Full name of the candidate")
    email: str = Field(description="Email address of the candidate")
    phone: str = Field(description="Phone number of the candidate")
    
    # Match Results
    overall_match_score: str = Field(description="Overall match score as percentage (e.g., '78%')")
    fit_category: str = Field(description="Fit category: Strong Fit / Good Fit / Moderate Fit / Weak Fit")
    
    # Experience
    experience_summary: ExperienceSummary = Field(description="Detailed experience comparison")
    
    # Skills
    matched_skills: list[str] = Field(description="List of skills from JD that are present in the resume")
    missing_required_skills: list[str] = Field(description="List of required skills from JD that are absent in resume")
    key_strengths: list[str] = Field(description="List of candidate's key strengths relevant to the role")
    skill_breakdown: SkillBreakdown = Field(description="Skill match percentages breakdown")
    
    # Insight
    recruiter_insight: str = Field(description="3-5 professional sentences summarizing candidate suitability")


# ---------------------------
# Create Model with Structured Output
# ---------------------------

load_dotenv()
GOOGLE_API_KEY = os.getenv("GOOGLE_API_KEY")

base_model = ChatGoogleGenerativeAI(
    model="gemini-2.5-flash",
    temperature=0,
    api_key=GOOGLE_API_KEY
)

# Bind structured output directly to the model
model = base_model.with_structured_output(Report)


# ---------------------------
# System Prompt
# ---------------------------

SYSTEM_PROMPT = """You are an expert AI-powered recruitment analyst.

Your role is to compare a structured Job Description (JD) and a parsed Resume,
including both skills and relevant work experience.

MATCHING RULES:
1. Consider minor variations and abbreviations as equivalent (e.g., "scikit" and "scikit-learn","nlp" and "natural language processing","ML" and "machine learning").
2. Only count a skill as matched if it is clearly present in resume text.
3. Do NOT assume skills that are not explicitly mentioned.

EXPERIENCE CALCULATION RULES:
1. The resume may list experience in date ranges (e.g., "2022–2024 worked as AI Engineer").
   - Calculate duration from start to end date (e.g., 2022–2024 = 2 years).
   - If end date is "Present" or "Current", calculate up to today's date.
   - Sum up total experience ONLY for roles that match the job title or role mentioned in the JD.
   - Do NOT count experience from unrelated roles toward the required experience.
2. Compare calculated relevant experience against the JD's required experience.
3. If experience meets or exceeds the requirement → Experience Matched ✅
4. If experience is less than required → Experience Gap identified ❌
5. If no relevant experience is found → Mark as No Relevant Experience ❌

CLASSIFICATION RULE (Skills + Experience combined):
- 80–100% → Strong Fit
- 60–79% → Good Fit
- 40–59% → Moderate Fit
- Below 40% → Weak Fit

Note: Experience match contributes to the overall score.
If experience is significantly short, it should lower the overall fit category.
"""


# ---------------------------
# Compare Function
# ---------------------------

def compare_with_agent(jd_dict: dict, resume_list: dict) -> Report:

    messages = [
        {"role": "system", "content": SYSTEM_PROMPT},
        {
            "role": "user",
            "content": f"""
Evaluate the following candidate against the job description.

Job Description:
{json.dumps(jd_dict, indent=2)}

Resume:
{json.dumps(resume_list, indent=2)}

Pre-calculated Match Result:
{calculate_match(jd_dict, resume_list)}

Instructions:
- Use the pre-calculated scores as-is. Do NOT recalculate or change them.
- Extract candidate info (name, email, phone) from the resume.
- Summarize skills, experience, and fit based on the data provided.
- Generate a professional recruiter-friendly structured report.
"""
        }
    ]

    # Directly invoke model with structured output bound
    response: Report = model.invoke(messages)

    return response