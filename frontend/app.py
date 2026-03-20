"""
Streamlit frontend for resume ranking via FastAPI.
Run with: streamlit run frontend/app.py
"""

import os

import requests
import streamlit as st


API_BASE_URL = os.getenv("API_BASE_URL", "http://localhost:8000")
RANK_ENDPOINT = f"{API_BASE_URL}/api/rank"


st.set_page_config(
    page_title="Resume Screening",
    page_icon="AI",
    layout="wide",
    initial_sidebar_state="collapsed",
)


st.markdown(
    """
<style>
@import url('https://fonts.googleapis.com/css2?family=Manrope:wght@400;500;600;700;800&family=Sora:wght@600;700&display=swap');

html, body, [class*="css"] { font-family: 'Manrope', sans-serif; }
.stApp {
    color: #172033;
    background:
        radial-gradient(circle at top left, rgba(83, 111, 255, 0.08), transparent 22%),
        radial-gradient(circle at top right, rgba(255, 179, 71, 0.08), transparent 18%),
        linear-gradient(180deg, #f7f8fc 0%, #f1f4f9 100%);
}
[data-testid="stHeader"] { background: rgba(247, 248, 252, 0.94); }
[data-testid="stSidebar"] { display: none; }
.block-container { max-width: 1440px; padding-top: 2.6rem; padding-bottom: 1rem; }

.topbar, .panel, .results-shell {
    background: rgba(255, 255, 255, 0.98);
    border: 1px solid #dde3ee;
    border-radius: 18px;
    box-shadow: 0 14px 30px rgba(28, 39, 60, 0.05);
}
.screening-marker + div[data-testid="stHorizontalBlock"] > div[data-testid="stColumn"] {
    background: rgba(255, 255, 255, 0.98);
    border: 1px solid #dde3ee;
    border-radius: 18px;
    padding: 0.85rem;
    box-shadow: 0 14px 30px rgba(28, 39, 60, 0.05);
}
.topbar {
    padding: 0.9rem 1rem;
    margin-bottom: 0.7rem;
}
.topbar-grid {
    display: grid;
    grid-template-columns: 1fr;
    gap: 1rem;
    align-items: center;
}
.eyebrow {
    color: #365dff;
    font-size: 0.72rem;
    font-weight: 800;
    letter-spacing: 0.12em;
    text-transform: uppercase;
}
.title {
    margin: 0.22rem 0 0.12rem;
    color: #0f172a;
    font-family: 'Sora', sans-serif;
    font-size: 1.5rem;
    font-weight: 700;
}
.subtitle {
    color: #596b87;
    font-size: 0.84rem;
    line-height: 1.35;
}
.panel, .results-shell {
    padding: 0.8rem 0.9rem;
    margin-bottom: 0.65rem;
}
.section-title {
    margin: 0;
    color: #0f172a;
    font-size: 0.95rem;
    font-weight: 800;
}
.section-copy {
    margin-top: 0.16rem;
    color: #62748e;
    font-size: 0.8rem;
    line-height: 1.35;
}
.upload-item {
    display: flex;
    justify-content: space-between;
    gap: 0.7rem;
    align-items: center;
    margin-top: 0.55rem;
    padding: 0.7rem 0.8rem;
    border-radius: 12px;
    border: 1px solid #e1e5ef;
    background: #f7f8fc;
}
.upload-name { color: #0f172a; font-size: 0.9rem; font-weight: 700; }
.upload-meta { color: #64748b; font-size: 0.8rem; }
.fit-badge, .skill-tag {
    display: inline-flex;
    align-items: center;
    padding: 0.28rem 0.62rem;
    border-radius: 999px;
    font-size: 0.74rem;
    font-weight: 700;
}
.fit-strong, .skill-matched { background: #dcfce7; color: #166534; }
.fit-good { background: #dbeafe; color: #1d4ed8; }
.fit-moderate { background: #fef3c7; color: #92400e; }
.fit-weak, .skill-missing { background: #fee2e2; color: #b91c1c; }
.rank-badge {
    display: inline-flex;
    align-items: center;
    justify-content: center;
    width: 2rem;
    height: 2rem;
    border-radius: 999px;
    background: #edf2ff;
    color: #365dff;
    font-size: 0.78rem;
    font-weight: 800;
}
.summary-table {
    width: 100%;
    border-collapse: collapse;
    font-size: 0.88rem;
}
.summary-table th {
    text-align: left;
    color: #64748b;
    font-size: 0.72rem;
    text-transform: uppercase;
    letter-spacing: 0.08em;
    padding: 0.8rem;
    border-bottom: 1px solid #e2e8f0;
}
.summary-table td {
    padding: 0.8rem;
    border-bottom: 1px solid #edf1f7;
    color: #1f2937;
}
.progress-wrap { margin: 0.55rem 0; }
.progress-label {
    display: flex;
    justify-content: space-between;
    color: #64748b;
    font-size: 0.8rem;
    margin-bottom: 0.24rem;
}
.progress-bar-bg {
    height: 8px;
    border-radius: 999px;
    background: #e5e7eb;
    overflow: hidden;
}
.progress-bar-fill {
    height: 100%;
    border-radius: 999px;
    background: linear-gradient(90deg, #2563eb, #60a5fa);
}
.mini-grid {
    display: grid;
    grid-template-columns: repeat(3, minmax(0, 1fr));
    gap: 0.6rem;
}
.mini-box {
    background: #f7f8fc;
    border: 1px solid #e1e5ef;
    border-radius: 12px;
    padding: 0.72rem;
}
.mini-label {
    color: #64748b;
    font-size: 0.7rem;
    font-weight: 800;
    text-transform: uppercase;
    letter-spacing: 0.08em;
}
.mini-value {
    margin-top: 0.18rem;
    color: #0f172a;
    font-size: 0.9rem;
    font-weight: 700;
}
.skills-wall {
    display: flex;
    flex-wrap: wrap;
    gap: 0.45rem;
}
.text-card, .strength-card {
    background: #f7f8fc;
    border: 1px solid #e1e5ef;
    border-radius: 12px;
    padding: 0.78rem;
    color: #334155;
    font-size: 0.88rem;
    line-height: 1.45;
}
.strength-stack {
    display: grid;
    gap: 0.5rem;
}
.stTextInput input, .stTextArea textarea, .stNumberInput input, .stMultiSelect [data-baseweb="select"] > div {
    border-radius: 12px !important;
    background: #ffffff !important;
    border: 1px solid #e1e5ef !important;
    color: #0f172a !important;
}
.stTextArea textarea { min-height: 120px !important; }
.stMarkdown p { margin-bottom: 0.2rem; }
.stTabs {
    margin-top: -0.15rem;
    border-bottom: none !important;
    box-shadow: none !important;
    background: transparent !important;
}
.stTabs > div {
    border-bottom: none !important;
    box-shadow: none !important;
    background: transparent !important;
}
div[data-testid="stTabs"] {
    border-bottom: none !important;
    box-shadow: none !important;
    background: transparent !important;
}
div[data-testid="stTabs"] > div {
    border-bottom: none !important;
    box-shadow: none !important;
    background: transparent !important;
}
.stFileUploader section {
    border-radius: 12px !important;
    background: #ffffff !important;
    border: 1px dashed #c5cfdf !important;
}
.stButton > button {
    min-height: 2.8rem;
    border-radius: 12px !important;
    border: none !important;
    background: linear-gradient(135deg, #365dff, #6784ff) !important;
    color: #ffffff !important;
    font-weight: 700 !important;
}
.stTabs [data-baseweb="tab-list"] {
    display: grid;
    grid-template-columns: repeat(2, minmax(0, 1fr));
    gap: 0.45rem;
    background: #e7eaf2;
    padding: 0.32rem;
    border-radius: 16px;
    border-bottom: none !important;
    box-shadow: none !important;
}
.stTabs [data-baseweb="tab"] {
    height: 40px;
    border-radius: 13px !important;
    background: transparent;
    color: #4f6077;
    font-weight: 700;
    padding-left: 1rem;
    padding-right: 1rem;
    justify-content: center;
    border-bottom: none !important;
}
.stTabs [aria-selected="true"] {
    background: linear-gradient(135deg, #365dff, #6784ff) !important;
    color: #ffffff !important;
    box-shadow: none !important;
    border-bottom: none !important;
}
.stTabs [data-baseweb="tab-highlight"] {
    display: none !important;
}
.stTabs::before,
.stTabs::after,
div[data-testid="stTabs"]::before,
div[data-testid="stTabs"]::after,
div[data-testid="stTabs"] > div::before,
div[data-testid="stTabs"] > div::after {
    display: none !important;
    content: none !important;
    border: none !important;
    box-shadow: none !important;
}
.stTabs [role="tablist"]::after,
.stTabs [role="tablist"]::before {
    display: none !important;
    content: none !important;
}
@media (max-width: 1000px) {
    .topbar-grid, .mini-grid { grid-template-columns: 1fr; }
}
</style>
""",
    unsafe_allow_html=True,
)


def fit_badge(category: str) -> str:
    text = (category or "").lower()
    css = "fit-strong" if "strong" in text else "fit-good" if "good" in text else "fit-moderate" if "moderate" in text else "fit-weak"
    return f'<span class="fit-badge {css}">{category}</span>'


def progress_bar(label: str, value_str: str) -> str:
    try:
        value = max(0.0, min(100.0, float(str(value_str).replace("%", "").strip())))
    except Exception:
        value = 0.0
    return f"""<div class="progress-wrap"><div class="progress-label"><span>{label}</span><span>{value:.0f}%</span></div><div class="progress-bar-bg"><div class="progress-bar-fill" style="width:{value}%"></div></div></div>"""


def rank_badge(rank: int) -> str:
    return f'<span class="rank-badge">#{rank}</span>'


def skill_tags(skills: list, tag_class: str) -> str:
    tags = "".join(f'<span class="skill-tag {tag_class}">{skill}</span>' for skill in skills)
    return f'<div class="skills-wall">{tags}</div>'


if "results" not in st.session_state:
    st.session_state["results"] = None
if "last_job_title" not in st.session_state:
    st.session_state["last_job_title"] = ""


st.markdown(
    f"""
<div class="topbar">
    <div class="topbar-grid">
        <div>
            <div class="eyebrow">Resume Screening Platform</div>
            <div class="title">Candidate Intelligence Dashboard</div>
            <div class="subtitle">Screen candidates, compare matches, and review decision-ready rankings from one compact workspace.</div>
        </div>
    </div>
</div>
""",
    unsafe_allow_html=True,
)

screening_tab, results_tab = st.tabs(["Screening", "Results"])

with screening_tab:
    st.markdown('<div class="screening-marker"></div>', unsafe_allow_html=True)
    left, right = st.columns([1.08, 0.92], gap="medium")
    with left:
        st.markdown('<div class="panel"><div class="section-title">Job configuration</div><div class="section-copy">Define the role and evaluation criteria.</div></div>', unsafe_allow_html=True)
        job_title = st.text_input("Job Title *", placeholder="Senior Python Developer")
        job_description = st.text_area("Job Description", placeholder="Paste role scope, responsibilities, and requirements...", height=120)
        c1, c2 = st.columns(2, gap="small")
        with c1:
            required_skills = st.text_input("Required Skills *", placeholder="Python, FastAPI, PostgreSQL, Docker")
            min_experience = st.number_input("Min Experience", min_value=0, max_value=30, value=2)
        with c2:
            preferred_skills = st.text_input("Preferred Skills", placeholder="Kubernetes, Terraform, React")
            education = st.multiselect("Education", ["B.Tech", "M.Tech", "MBA", "BCA", "MCA", "PhD", "Diploma", "B.Sc"])

    with right:
        st.markdown('<div class="panel"><div class="section-title">Resume upload</div><div class="section-copy">Upload the candidate files for this screening run.</div></div>', unsafe_allow_html=True)
        uploaded_files = st.file_uploader("Upload resumes", type=["pdf", "docx", "txt"], accept_multiple_files=True, label_visibility="collapsed")
        if uploaded_files:
            rows = []
            for file in uploaded_files:
                size_kb = len(file.getbuffer()) / 1024
                rows.append(f'<div class="upload-item"><div><div class="upload-name">{file.name}</div><div class="upload-meta">{(file.type or "unknown").upper()}</div></div><div class="upload-meta">{size_kb:.1f} KB</div></div>')
            st.markdown(f'<div class="panel"><div class="section-title">{len(uploaded_files)} file(s) selected</div><div class="section-copy">Ready for ranking.</div>{"".join(rows)}</div>', unsafe_allow_html=True)
        else:
            st.markdown('<div class="panel"><div class="section-title">No files uploaded</div><div class="section-copy">Add resumes to start the screening process.</div></div>', unsafe_allow_html=True)

    if st.button("Rank candidates", use_container_width=True):
        if not job_title or not required_skills:
            st.warning("Please fill in the required fields: Job Title and Required Skills.")
            st.stop()
        if not uploaded_files:
            st.warning("Please upload at least one resume.")
            st.stop()

        with st.spinner("Ranking candidates..."):
            try:
                files_payload = [("resumes", (file.name, file.getbuffer(), file.type or "application/octet-stream")) for file in uploaded_files]
                form_data = {
                    "job_title": job_title,
                    "job_description": job_description,
                    "required_skills": required_skills,
                    "preferred_skills": preferred_skills,
                    "min_experience": str(min_experience),
                    "education": ",".join(education),
                }
                response = requests.post(RANK_ENDPOINT, data=form_data, files=files_payload, timeout=300)
                response.raise_for_status()
                st.session_state["results"] = response.json()["candidates"]
                st.session_state["last_job_title"] = job_title
                st.success("Ranking complete. Open the Results tab.")
            except requests.exceptions.ConnectionError:
                st.error(f"Cannot connect to API at `{API_BASE_URL}`. Is the server running?\n\n`uvicorn api.main:app --reload`")
            except requests.exceptions.Timeout:
                st.error("The API request timed out. Try fewer resumes or check the server.")
            except requests.exceptions.HTTPError:
                st.error(f"API Error {response.status_code}: {response.text}")

with results_tab:
    candidates = st.session_state["results"]
    if not candidates:
        st.markdown('<div class="results-shell"><div class="section-title">No results available</div><div class="section-copy">Run a screening from the left tab to generate candidate rankings.</div></div>', unsafe_allow_html=True)
    else:
        top_candidate = candidates[0]
        avg_score = sum(candidate["score_breakdown"]["final_score"] for candidate in candidates) / len(candidates)
        strong_matches = sum(1 for candidate in candidates if "strong" in candidate["fit_category"].lower())

        st.markdown(
            f"""
<div class="results-shell">
    <div class="mini-grid">
        <div class="mini-box"><div class="mini-label">Role</div><div class="mini-value">{st.session_state.get('last_job_title', 'Selected role')}</div></div>
        <div class="mini-box"><div class="mini-label">Top candidate</div><div class="mini-value">{top_candidate['name']} · {top_candidate['score_breakdown']['final_score']:.0f}/100</div></div>
        <div class="mini-box"><div class="mini-label">Strong fits</div><div class="mini-value">{strong_matches} candidates · Avg {avg_score:.0f}/100</div></div>
    </div>
</div>
""",
            unsafe_allow_html=True,
        )

        leaderboard_tab, detail_tab = st.tabs(["Leaderboard", "Candidate detail"])

        with leaderboard_tab:
            rows_html = ""
            for candidate in candidates:
                rows_html += f"""
                <tr>
                    <td>{rank_badge(candidate['rank'])}</td>
                    <td><strong>{candidate['name']}</strong><br><span class="section-copy">{candidate['filename']}</span></td>
                    <td><strong>{candidate['score_breakdown']['final_score']:.0f}</strong></td>
                    <td>{fit_badge(candidate['fit_category'])}</td>
                    <td>{candidate['experience_summary']['experience_status']}</td>
                    <td>{candidate['skill_breakdown']['required_skills_match_percent']}</td>
                </tr>
                """
            st.markdown(f'<div class="results-shell"><table class="summary-table"><thead><tr><th>Rank</th><th>Candidate</th><th>Score</th><th>Fit</th><th>Experience</th><th>Skills</th></tr></thead><tbody>{rows_html}</tbody></table></div>', unsafe_allow_html=True)

        with detail_tab:
            options = [f"#{candidate['rank']} {candidate['name']}" for candidate in candidates]
            selected_label = st.selectbox("Select candidate", options, label_visibility="collapsed")
            candidate = candidates[options.index(selected_label)]
            score = candidate["score_breakdown"]
            experience = candidate["experience_summary"]
            skills = candidate["skill_breakdown"]

            left, right = st.columns(2, gap="medium")
            with left:
                st.markdown(
                    f"""
<div class="detail-shell">
    <div class="section-title">{candidate['name']}</div>
    <div class="section-copy">{candidate['email']} | {candidate['phone']}</div>
    <div style="margin:0.55rem 0">{fit_badge(candidate['fit_category'])}</div>
    {progress_bar('Required skills match', skills['required_skills_match_percent'])}
    {progress_bar('Preferred skills match', skills['preferred_skills_match_percent'])}
</div>
<div class="detail-shell">
    <div class="section-title">Experience</div>
    <div class="mini-grid">
        <div class="mini-box"><div class="mini-label">Required</div><div class="mini-value">{experience['required_experience']}</div></div>
        <div class="mini-box"><div class="mini-label">Found</div><div class="mini-value">{experience['relevant_experience_found']}</div></div>
        <div class="mini-box"><div class="mini-label">Status</div><div class="mini-value">{experience['experience_status']}</div></div>
    </div>
</div>
""",
                    unsafe_allow_html=True,
                )
                st.markdown(f'<div class="detail-shell"><div class="section-title">Matched skills</div>{skill_tags(candidate["matched_skills"], "skill-matched")}</div>', unsafe_allow_html=True)
                if candidate["missing_required_skills"]:
                    st.markdown(f'<div class="detail-shell"><div class="section-title">Missing skills</div>{skill_tags(candidate["missing_required_skills"], "skill-missing")}</div>', unsafe_allow_html=True)

            with right:
                strengths_html = "".join(f'<div class="strength-card">{item}</div>' for item in candidate["key_strengths"])
                st.markdown(f'<div class="detail-shell"><div class="section-title">Key strengths</div><div class="strength-stack">{strengths_html}</div></div>', unsafe_allow_html=True)
                st.markdown(f'<div class="detail-shell"><div class="section-title">Recruiter insight</div><div class="text-card">{candidate["recruiter_insight"]}</div></div>', unsafe_allow_html=True)
                st.markdown(
                    f"""
<div class="detail-shell">
    <div class="section-title">Score breakdown</div>
    <div class="text-card">
        Required Skills: {score['required_pct']}%<br>
        Preferred Skills: {score['preferred_pct']}%<br>
        Education: {score['degree_score']}%<br>
        Final Score: {score['final_score']}
    </div>
</div>
""",
                    unsafe_allow_html=True,
                )
