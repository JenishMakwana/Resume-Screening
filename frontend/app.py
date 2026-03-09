"""
frontend/UI2.py
────────────────
Streamlit frontend — calls FastAPI at API_BASE_URL instead of importing backend directly.
Run with:  streamlit run frontend/UI2.py
"""

import streamlit as st
import requests
import os

# ─────────────────────────────────────────────
# CONFIG
# ─────────────────────────────────────────────
API_BASE_URL = os.getenv("API_BASE_URL", "http://localhost:8000")
RANK_ENDPOINT = os.getenv("API_BASE_URL", "http://localhost:5678/webhook/resume-ranker")


st.set_page_config(
    page_title="AI Resume Ranker",
    page_icon="🎯",
    layout="wide",
    initial_sidebar_state="collapsed"
)

# ─────────────────────────────────────────────
# CUSTOM CSS  (unchanged from your design)
# ─────────────────────────────────────────────
st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600;700&family=Space+Grotesk:wght@400;500;600;700&display=swap');

html, body, [class*="css"] { font-family: 'Inter', sans-serif; }
.stApp { background: #0f1117; color: #e2e8f0; }

.hero-header {
    background: linear-gradient(135deg, #1a1f2e 0%, #16213e 50%, #0f3460 100%);
    border: 1px solid rgba(99,179,237,0.15); border-radius: 16px;
    padding: 2.5rem 3rem; margin-bottom: 2rem; position: relative; overflow: hidden;
}
.hero-header::before {
    content:''; position:absolute; top:-50%; right:-10%;
    width:400px; height:400px;
    background:radial-gradient(circle,rgba(99,179,237,0.08) 0%,transparent 70%);
}
.hero-title {
    font-family:'Space Grotesk',sans-serif; font-size:2.2rem; font-weight:700;
    background:linear-gradient(135deg,#63b3ed,#a78bfa);
    -webkit-background-clip:text; -webkit-text-fill-color:transparent; margin:0 0 0.4rem 0;
}
.hero-subtitle { color:#94a3b8; font-size:1rem; margin:0; }
.section-title {
    font-family:'Space Grotesk',sans-serif; font-size:1rem; font-weight:600;
    color:#63b3ed; text-transform:uppercase; letter-spacing:0.08em; margin-bottom:1rem;
}
.fit-badge {
    display:inline-block; padding:0.25rem 0.9rem; border-radius:999px;
    font-size:0.8rem; font-weight:600; letter-spacing:0.04em;
}
.fit-strong  { background:rgba(104,211,145,0.15); color:#68d391; border:1px solid rgba(104,211,145,0.3); }
.fit-good    { background:rgba(99,179,237,0.15);  color:#63b3ed; border:1px solid rgba(99,179,237,0.3); }
.fit-moderate{ background:rgba(246,173,85,0.15);  color:#f6ad55; border:1px solid rgba(246,173,85,0.3); }
.fit-weak    { background:rgba(252,129,129,0.15); color:#fc8181; border:1px solid rgba(252,129,129,0.3); }
.rank-badge {
    display:inline-flex; align-items:center; justify-content:center;
    width:2.5rem; height:2.5rem; border-radius:50%;
    font-family:'Space Grotesk',sans-serif; font-weight:700; font-size:1rem; margin-right:0.75rem;
}
.rank-1 { background:linear-gradient(135deg,#f6d365,#fda085); color:#1a1a1a; }
.rank-2 { background:linear-gradient(135deg,#c0c0c0,#e8e8e8); color:#1a1a1a; }
.rank-3 { background:linear-gradient(135deg,#cd7f32,#e8a96a); color:#1a1a1a; }
.rank-other { background:#2d3748; color:#94a3b8; }
.score-display {
    text-align:center; padding:1rem;
    background:rgba(99,179,237,0.06); border-radius:12px; border:1px solid rgba(99,179,237,0.1);
}
.score-number {
    font-family:'Space Grotesk',sans-serif; font-size:2.8rem; font-weight:700;
    background:linear-gradient(135deg,#63b3ed,#a78bfa);
    -webkit-background-clip:text; -webkit-text-fill-color:transparent; line-height:1;
}
.score-label { color:#64748b; font-size:0.75rem; text-transform:uppercase; letter-spacing:0.1em; margin-top:0.3rem; }
.info-row { display:flex; gap:1.5rem; flex-wrap:wrap; margin:0.75rem 0; }
.info-item { display:flex; align-items:center; gap:0.4rem; color:#94a3b8; font-size:0.875rem; }
.info-item strong { color:#e2e8f0; }
.skill-tag { display:inline-block; padding:0.2rem 0.65rem; border-radius:6px; font-size:0.78rem; font-weight:500; margin:0.15rem; }
.skill-matched { background:rgba(104,211,145,0.12); color:#68d391; border:1px solid rgba(104,211,145,0.25); }
.skill-missing  { background:rgba(252,129,129,0.12); color:#fc8181; border:1px solid rgba(252,129,129,0.25); }
.progress-wrap { margin:0.5rem 0; }
.progress-label { display:flex; justify-content:space-between; font-size:0.8rem; color:#94a3b8; margin-bottom:0.3rem; }
.progress-bar-bg { background:#2d3748; border-radius:999px; height:8px; overflow:hidden; }
.progress-bar-fill { height:100%; border-radius:999px; background:linear-gradient(90deg,#63b3ed,#a78bfa); }
.insight-box {
    background:rgba(167,139,250,0.08); border:1px solid rgba(167,139,250,0.2);
    border-left:3px solid #a78bfa; border-radius:0 10px 10px 0;
    padding:1rem 1.25rem; color:#c4b5fd; font-size:0.9rem; line-height:1.6;
}
.exp-row { display:grid; grid-template-columns:repeat(3,1fr); gap:0.75rem; margin-top:0.5rem; }
.exp-item { background:rgba(99,179,237,0.06); border:1px solid rgba(99,179,237,0.1); border-radius:10px; padding:0.75rem 1rem; }
.exp-item-label { font-size:0.72rem; text-transform:uppercase; letter-spacing:0.08em; color:#64748b; margin-bottom:0.3rem; }
.exp-item-value { font-size:0.9rem; font-weight:500; color:#e2e8f0; }
.summary-table { width:100%; border-collapse:collapse; font-size:0.875rem; }
.summary-table th { background:rgba(99,179,237,0.1); color:#63b3ed; padding:0.65rem 1rem; text-align:left; font-weight:600; border-bottom:1px solid rgba(99,179,237,0.15); }
.summary-table td { padding:0.65rem 1rem; border-bottom:1px solid rgba(255,255,255,0.04); color:#cbd5e1; }
.summary-table tr:hover td { background:rgba(99,179,237,0.04); }
.styled-divider { height:1px; background:linear-gradient(90deg,transparent,rgba(99,179,237,0.3),transparent); margin:2rem 0; }
.stTextInput>div>div>input,.stTextArea>div>div>textarea,.stNumberInput>div>div>input {
    background:#1e2433!important; border:1px solid rgba(99,179,237,0.2)!important;
    border-radius:8px!important; color:#e2e8f0!important;
}
.stMultiSelect>div>div { background:#1e2433!important; border:1px solid rgba(99,179,237,0.2)!important; border-radius:8px!important; }
.stButton>button {
    background:linear-gradient(135deg,#3b82f6,#8b5cf6)!important; color:white!important;
    border:none!important; border-radius:10px!important; padding:0.65rem 2rem!important;
    font-weight:600!important; font-size:1rem!important; width:100%;
}
div[data-testid="stExpander"] { background:#1e2433!important; border:1px solid rgba(99,179,237,0.12)!important; border-radius:10px!important; }
</style>
""", unsafe_allow_html=True)


# ─────────────────────────────────────────────
# HELPERS
# ─────────────────────────────────────────────
def fit_badge(category: str) -> str:
    cat = category.lower()
    css = "fit-strong" if "strong" in cat else "fit-good" if "good" in cat else "fit-moderate" if "moderate" in cat else "fit-weak"
    return f'<span class="fit-badge {css}">{category}</span>'

def progress_bar(label: str, value_str: str) -> str:
    try:
        val = float(str(value_str).replace("%", "").strip())
    except Exception:
        val = 0
    return f"""<div class="progress-wrap">
        <div class="progress-label"><span>{label}</span><span>{value_str}</span></div>
        <div class="progress-bar-bg"><div class="progress-bar-fill" style="width:{val}%"></div></div>
    </div>"""

def rank_badge(rank: int) -> str:
    css = {1:"rank-1",2:"rank-2",3:"rank-3"}.get(rank,"rank-other")
    return f'<span class="rank-badge {css}">#{rank}</span>'

def skill_tags(skills: list, tag_class: str) -> str:
    return " ".join(f'<span class="skill-tag {tag_class}">{s}</span>' for s in skills)


# ─────────────────────────────────────────────
# HERO HEADER
# ─────────────────────────────────────────────
st.markdown("""
<div class="hero-header">
    <p class="hero-title">🎯 AI Resume Ranker</p>
    <p class="hero-subtitle">Upload resumes and define a job description to intelligently rank candidates using AI.</p>
</div>""", unsafe_allow_html=True)


# ─────────────────────────────────────────────
# INPUTS
# ─────────────────────────────────────────────
left_col, right_col = st.columns([1.1, 0.9], gap="large")

with left_col:
    st.markdown('<div class="section-title">📋 Job Description</div>', unsafe_allow_html=True)
    job_title        = st.text_input("Job Title *", placeholder="e.g. Senior Python Developer")
    job_description  = st.text_area("Job Description", placeholder="Paste the full job description here...", height=130)
    required_skills  = st.text_input("Required Skills (comma-separated) *", placeholder="Python, FastAPI, PostgreSQL, Docker")
    preferred_skills = st.text_input("Preferred Skills (comma-separated)", placeholder="Kubernetes, Terraform, React")
    c1, c2 = st.columns(2)
    with c1:
        min_experience = st.number_input("Min Experience (years)", min_value=0, max_value=30, value=2)
    with c2:
        education = st.multiselect("Education", ["B.Tech", "M.Tech", "MBA", "BCA", "MCA", "PhD", "Diploma"])

with right_col:
    st.markdown('<div class="section-title">📂 Upload Resumes</div>', unsafe_allow_html=True)
    uploaded_files = st.file_uploader(
        "Drop resumes here", type=["pdf", "docx", "txt"],
        accept_multiple_files=True, label_visibility="collapsed"
    )
    if uploaded_files:
        st.markdown(f"""
        <div style="background:rgba(104,211,145,0.08);border:1px solid rgba(104,211,145,0.2);
             border-radius:10px;padding:0.75rem 1rem;margin-top:0.5rem;">
            ✅ <strong style="color:#68d391">{len(uploaded_files)} file(s)</strong>
            <span style="color:#94a3b8"> ready for analysis</span>
        </div>""", unsafe_allow_html=True)
        for f in uploaded_files:
            size_kb = len(f.getbuffer()) / 1024
            st.markdown(f'<div style="color:#64748b;font-size:0.8rem;padding:0.15rem 0.5rem;">📄 {f.name} — {size_kb:.1f} KB</div>', unsafe_allow_html=True)

    st.markdown("<br>", unsafe_allow_html=True)
    rank_btn = st.button("🚀 Rank Candidates", use_container_width=True)


# ─────────────────────────────────────────────
# CALL FastAPI
# ─────────────────────────────────────────────
if rank_btn:

    if not job_title or not required_skills:
        st.warning("⚠️ Please fill in the required fields: Job Title and Required Skills.")
        st.stop()
    if not uploaded_files:
        st.warning("⚠️ Please upload at least one resume.")
        st.stop()

    with st.spinner():
        try:
            # Build multipart form-data
            files_payload = [
                ("resumes", (f.name, f.getbuffer(), f.type or "application/octet-stream"))
                for f in uploaded_files
            ]
            form_data = {
                "job_title":        job_title,
                "job_description":  job_description,
                "required_skills":  required_skills,
                "preferred_skills": preferred_skills,
                "min_experience":   str(min_experience),
                "education":        ",".join(education),
            }

            response = requests.post(
                RANK_ENDPOINT,
                data  = form_data,
                files = files_payload,
                timeout = 300,     # 5 min — LLM calls can be slow
            )
            response.raise_for_status()
            api_result = response.json()

        except requests.exceptions.ConnectionError:
            st.error(f"❌ Cannot connect to API at `{API_BASE_URL}`. Is the server running?\n\n`uvicorn api.main:app --reload`")
            st.stop()
        except requests.exceptions.Timeout:
            st.error("❌ API request timed out. Try fewer resumes or check the server.")
            st.stop()
        except requests.exceptions.HTTPError as e:
            st.error(f"❌ API Error {response.status_code}: {response.text}")
            st.stop()

    candidates = api_result["candidates"]
    st.success(f"✅ Ranking Complete — {len(candidates)} candidate(s) processed")

    # ── Leaderboard ──────────────────────────────────────
    st.markdown('<div class="styled-divider"></div>', unsafe_allow_html=True)
    st.markdown('<div class="section-title">🏆 Leaderboard</div>', unsafe_allow_html=True)

    rows_html = ""
    for c in candidates:
        fit = c["fit_category"]
        rows_html += f"""
        <tr>
            <td>{rank_badge(c['rank'])}</td>
            <td><strong style="color:#e2e8f0">{c['name']}</strong><br>
                <span style="color:#64748b;font-size:0.75rem">{c['filename']}</span></td>
            <td><strong style="color:#63b3ed;font-size:1.1rem">{c['score_breakdown']['final_score']:.0f}</strong>
                <span style="color:#475569">/100</span></td>
            <td>{fit_badge(fit)}</td>
            <td style="color:#94a3b8">{c['experience_summary']['experience_status']}</td>
            <td style="color:#94a3b8">{c['skill_breakdown']['required_skills_match_percent']}</td>
        </tr>"""

    st.markdown(f"""
    <table class="summary-table">
        <thead><tr>
            <th>Rank</th><th>Candidate</th><th>Score</th>
            <th>Fit</th><th>Experience</th><th>Skills Match</th>
        </tr></thead>
        <tbody>{rows_html}</tbody>
    </table>""", unsafe_allow_html=True)

    # ── Detailed Cards ────────────────────────────────────
    st.markdown('<div class="styled-divider"></div>', unsafe_allow_html=True)
    st.markdown('<div class="section-title">📋 Detailed Reports</div>', unsafe_allow_html=True)

    for c in candidates:
        rank  = c["rank"]
        score = c["score_breakdown"]
        exp   = c["experience_summary"]
        sb    = c["skill_breakdown"]
        emoji = "🥇" if rank==1 else "🥈" if rank==2 else "🥉" if rank==3 else "📄"

        with st.expander(
            f"{emoji}  #{rank} — {c['name']}  ·  Score: {score['final_score']:.0f}/100  ·  {c['fit_category']}",
            expanded=(rank == 1)
        ):
            col_score, col_info = st.columns([1, 3], gap="large")

            with col_score:
                st.markdown(f"""
                <div class="score-display">
                    <div class="score-number">{score['final_score']:.0f}</div>
                    <div class="score-label">Final Score / 100</div><br>
                    {fit_badge(c['fit_category'])}
                </div>""", unsafe_allow_html=True)

            with col_info:
                st.markdown(f"""
                <div style="padding-top:0.5rem">
                    <div style="font-family:'Space Grotesk',sans-serif;font-size:1.4rem;
                         font-weight:700;color:#e2e8f0;margin-bottom:0.5rem">
                        {rank_badge(rank)}{c['name']}
                    </div>
                    <div class="info-row">
                        <div class="info-item">✉️ <strong>{c['email']}</strong></div>
                        <div class="info-item">📞 <strong>{c['phone']}</strong></div>
                    </div>
                    <div style="margin-top:0.75rem">
                        {progress_bar('Required Skills Match',  sb['required_skills_match_percent'])}
                        {progress_bar('Preferred Skills Match', sb['preferred_skills_match_percent'])}
                    </div>
                </div>""", unsafe_allow_html=True)

            st.markdown('<div style="height:1rem"></div>', unsafe_allow_html=True)
            left, right = st.columns(2, gap="large")

            with left:
                st.markdown('<div class="section-title">👔 Experience</div>', unsafe_allow_html=True)
                st.markdown(f"""
                <div class="exp-row">
                    <div class="exp-item"><div class="exp-item-label">Required</div>
                        <div class="exp-item-value">{exp['required_experience']}</div></div>
                    <div class="exp-item"><div class="exp-item-label">Found</div>
                        <div class="exp-item-value">{exp['relevant_experience_found']}</div></div>
                    <div class="exp-item"><div class="exp-item-label">Status</div>
                        <div class="exp-item-value">{exp['experience_status']}</div></div>
                </div>""", unsafe_allow_html=True)

                st.markdown('<br><div class="section-title">✅ Matched Skills</div>', unsafe_allow_html=True)
                st.markdown(skill_tags(c["matched_skills"], "skill-matched"), unsafe_allow_html=True)

                if c["missing_required_skills"]:
                    st.markdown('<br><div class="section-title">❌ Missing Skills</div>', unsafe_allow_html=True)
                    st.markdown(skill_tags(c["missing_required_skills"], "skill-missing"), unsafe_allow_html=True)
                else:
                    st.markdown('<br>', unsafe_allow_html=True)
                    st.success("✅ All required skills matched!")

            with right:
                st.markdown('<div class="section-title">💪 Key Strengths</div>', unsafe_allow_html=True)
                for strength in c["key_strengths"]:
                    st.markdown(f'<div style="color:#94a3b8;font-size:0.875rem;padding:0.25rem 0;border-bottom:1px solid rgba(255,255,255,0.04)">→ {strength}</div>', unsafe_allow_html=True)

                st.markdown('<br><div class="section-title">💡 Recruiter Insight</div>', unsafe_allow_html=True)
                st.markdown(f'<div class="insight-box">{c["recruiter_insight"]}</div>', unsafe_allow_html=True)

                # ── Score Breakdown Detail ─────────────────
                with st.expander("📊 Score Breakdown Detail"):
                    st.markdown(f"""
                    | Metric | Score |
                    |---|---|
                    | Required Skills | `{score['required_pct']}%` |
                    | Preferred Skills | `{score['preferred_pct']}%` |
                    | Education | `{score['degree_score']}%` |
                    | **Final Score** | **`{score['final_score']}`** |
                    """)
                    if score["matched_education"]:
                        st.markdown(f"**Matched Education:** {', '.join(score['matched_education'])}")
                    if score["missing_preferred"]:
                        st.markdown(f"**Missing Preferred Skills:** {', '.join(score['missing_preferred'])}")

