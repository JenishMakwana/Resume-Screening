"""
Streamlit frontend for resume ranking via n8n webhook.
Run with: streamlit run frontend/app1.py
"""

import os

import requests
import streamlit as st


N8N_WEBHOOK_URL = os.getenv(
    "N8N_WEBHOOK_URL",
    "https://jenishmakwana.app.n8n.cloud/webhook-test/4d65fa7f-edc2-4e14-8865-edd5f9f69fdb",
)


st.set_page_config(
    page_title="AI Resume Ranker",
    page_icon="AI",
    layout="wide",
    initial_sidebar_state="collapsed",
)


st.markdown(
    """
<style>
@import url('https://fonts.googleapis.com/css2?family=Manrope:wght@400;500;600;700;800&family=Space+Grotesk:wght@500;700&display=swap');

html, body, [class*="css"] { font-family: 'Manrope', sans-serif; }
.stApp {
    color: #e7eef8;
    background:
        radial-gradient(circle at top left, rgba(34,197,94,0.10), transparent 25%),
        radial-gradient(circle at top right, rgba(59,130,246,0.14), transparent 28%),
        linear-gradient(180deg, #07111d 0%, #0b1422 48%, #09111d 100%);
}
.block-container { max-width: 1220px; padding-top: 1rem; padding-bottom: 3rem; }
[data-testid="stHeader"] { background: rgba(7, 17, 29, 0.35); }

.hero, .panel, .summary-shell, .table-shell {
    border: 1px solid rgba(125, 170, 230, 0.16);
    border-radius: 24px;
    background: linear-gradient(180deg, rgba(10, 22, 40, 0.94), rgba(8, 16, 29, 0.94));
    box-shadow: 0 24px 60px rgba(2, 8, 20, 0.32);
}
.hero {
    padding: 2.4rem;
    margin-bottom: 1rem;
    overflow: hidden;
    position: relative;
}
.hero::after {
    content: "";
    position: absolute;
    right: -60px;
    top: -60px;
    width: 240px;
    height: 240px;
    border-radius: 50%;
    background: radial-gradient(circle, rgba(94, 234, 212, 0.16), transparent 65%);
}
.eyebrow {
    display: inline-block;
    padding: 0.38rem 0.8rem;
    border-radius: 999px;
    color: #b9fff3;
    background: rgba(94, 234, 212, 0.10);
    border: 1px solid rgba(94, 234, 212, 0.20);
    font-size: 0.74rem;
    font-weight: 800;
    letter-spacing: 0.12em;
    text-transform: uppercase;
}
.hero-title {
    margin: 0.9rem 0 0.55rem;
    font-family: 'Space Grotesk', sans-serif;
    font-size: clamp(2rem, 4vw, 3.3rem);
    line-height: 1.02;
    letter-spacing: -0.04em;
}
.hero-title span { color: #5eead4; }
.hero-copy {
    max-width: 760px;
    color: #b9cbe1;
    line-height: 1.75;
    font-size: 1rem;
    margin: 0;
}
.hero-pills, .stats-grid {
    display: grid;
    gap: 0.9rem;
}
.hero-pills {
    grid-template-columns: repeat(3, minmax(0, 1fr));
    margin-top: 1.2rem;
}
.hero-pill, .stat-card {
    padding: 0.95rem 1rem;
    border-radius: 18px;
    border: 1px solid rgba(125, 170, 230, 0.14);
    background: rgba(13, 26, 45, 0.78);
}
.hero-pill strong, .stat-value {
    display: block;
    color: #f4f8fd;
    font-family: 'Space Grotesk', sans-serif;
    font-size: 1.05rem;
}
.hero-pill span, .stat-meta {
    color: #90a6c3;
    font-size: 0.86rem;
}
.stats-grid {
    grid-template-columns: repeat(4, minmax(0, 1fr));
    margin: 0 0 1.2rem;
}
.stat-label, .section-kicker, .metric-label {
    color: #5eead4;
    font-size: 0.74rem;
    font-weight: 800;
    letter-spacing: 0.12em;
    text-transform: uppercase;
}
.stat-value { margin-top: 0.35rem; font-size: 1.35rem; }
.panel { padding: 1.35rem; margin-bottom: 0.9rem; }
.section-title {
    margin: 0.3rem 0 0.35rem;
    color: #f4f8fd;
    font-family: 'Space Grotesk', sans-serif;
    font-size: 1.1rem;
}
.section-copy, .empty-state {
    color: #90a6c3;
    line-height: 1.7;
    font-size: 0.92rem;
}
.summary-shell, .table-shell { padding: 1.15rem; margin-top: 1.25rem; }
.summary-grid {
    display: grid;
    grid-template-columns: 1.2fr repeat(3, minmax(0, 0.7fr));
    gap: 1rem;
    align-items: center;
}
.metric-card {
    padding: 1rem;
    border-radius: 18px;
    border: 1px solid rgba(125, 170, 230, 0.14);
    background: rgba(12, 24, 42, 0.76);
}
.metric-value {
    margin-top: 0.35rem;
    color: #ffffff;
    font-family: 'Space Grotesk', sans-serif;
    font-size: 1.45rem;
    font-weight: 700;
}
.metric-foot { color: #9cb0ca; font-size: 0.83rem; }
.summary-table { width: 100%; border-collapse: collapse; }
.summary-table th {
    color: #b8ebff;
    font-size: 0.76rem;
    text-transform: uppercase;
    letter-spacing: 0.10em;
    text-align: left;
    padding: 0.9rem 1rem;
    background: rgba(14, 30, 52, 0.82);
    border-bottom: 1px solid rgba(125, 170, 230, 0.14);
}
.summary-table td {
    padding: 0.95rem 1rem;
    color: #d4dfed;
    border-bottom: 1px solid rgba(255,255,255,0.05);
}
.summary-table tr:hover td { background: rgba(96, 165, 250, 0.05); }
.fit-badge, .skill-tag {
    display: inline-flex;
    align-items: center;
    padding: 0.35rem 0.75rem;
    border-radius: 999px;
    font-size: 0.78rem;
    font-weight: 700;
}
.fit-strong, .skill-matched { background: rgba(74,222,128,0.12); color: #88f0b1; border: 1px solid rgba(74,222,128,0.24); }
.fit-good { background: rgba(96,165,250,0.12); color: #8bc3ff; border: 1px solid rgba(96,165,250,0.22); }
.fit-moderate { background: rgba(245,158,11,0.12); color: #ffd071; border: 1px solid rgba(245,158,11,0.20); }
.fit-weak, .skill-missing { background: rgba(251,113,133,0.13); color: #ff9caf; border: 1px solid rgba(251,113,133,0.22); }
.rank-badge {
    display: inline-flex; align-items: center; justify-content: center;
    width: 2.5rem; height: 2.5rem; border-radius: 50%;
    font-family: 'Space Grotesk', sans-serif; font-weight: 700;
}
.rank-1 { background: linear-gradient(135deg, #fde68a, #fb7185); color: #1a1a1a; }
.rank-2 { background: linear-gradient(135deg, #dbe6f4, #99b5d8); color: #13253b; }
.rank-3 { background: linear-gradient(135deg, #fdba74, #f59e0b); color: #231100; }
.rank-other { background: rgba(125,170,230,0.12); color: #c8d8ec; }
.score-card, .exp-card, .insight-box, .strength-item {
    border-radius: 18px;
    border: 1px solid rgba(125, 170, 230, 0.13);
    background: rgba(12, 24, 42, 0.78);
}
.score-card { padding: 1.1rem; text-align: center; }
.score-number {
    color: #ffffff;
    font-family: 'Space Grotesk', sans-serif;
    font-size: 2.7rem;
    font-weight: 700;
    line-height: 1;
}
.score-label { color: #90a6c3; font-size: 0.76rem; letter-spacing: 0.10em; text-transform: uppercase; margin-top: 0.35rem; }
.progress-wrap { margin: 0.65rem 0; }
.progress-label { display: flex; justify-content: space-between; color: #bdd0e5; font-size: 0.84rem; margin-bottom: 0.32rem; }
.progress-bar-bg { height: 9px; border-radius: 999px; background: #22334d; overflow: hidden; }
.progress-bar-fill { height: 100%; border-radius: 999px; background: linear-gradient(90deg, #5eead4, #60a5fa); }
.exp-grid { display: grid; grid-template-columns: repeat(3, minmax(0, 1fr)); gap: 0.75rem; }
.exp-card { padding: 0.9rem; }
.exp-label { color: #90a6c3; font-size: 0.74rem; text-transform: uppercase; letter-spacing: 0.10em; }
.exp-value { margin-top: 0.35rem; color: #f4f8fd; font-weight: 700; }
.skills-wall, .strength-list { display: flex; flex-wrap: wrap; gap: 0.5rem; }
.strength-item, .insight-box { padding: 0.9rem 1rem; color: #d4dfed; line-height: 1.65; }
.stTextInput input, .stTextArea textarea, .stNumberInput input, .stMultiSelect [data-baseweb="select"] > div {
    border-radius: 16px !important;
    background: rgba(13, 24, 43, 0.95) !important;
    border: 1px solid rgba(125,170,230,0.18) !important;
    color: #f4f8fd !important;
}
.stButton > button {
    min-height: 3.2rem;
    border: none !important;
    border-radius: 16px !important;
    font-size: 1rem !important;
    font-weight: 800 !important;
    color: #07111d !important;
    background: linear-gradient(135deg, #5eead4, #60a5fa) !important;
}
div[data-testid="stExpander"] {
    border-radius: 22px !important;
    border: 1px solid rgba(125,170,230,0.14) !important;
    background: linear-gradient(180deg, rgba(10,22,40,0.95), rgba(8,16,29,0.95)) !important;
    overflow: hidden;
}
@media (max-width: 1000px) {
    .hero-pills, .stats-grid, .summary-grid, .exp-grid { grid-template-columns: 1fr; }
}
</style>
""",
    unsafe_allow_html=True,
)


def fit_badge(category: str) -> str:
    category_lower = (category or "").lower()
    css = "fit-strong" if "strong" in category_lower else "fit-good" if "good" in category_lower else "fit-moderate" if "moderate" in category_lower else "fit-weak"
    return f'<span class="fit-badge {css}">{category}</span>'


def progress_bar(label: str, value_str: str) -> str:
    try:
        value = max(0.0, min(100.0, float(str(value_str).replace("%", "").strip())))
    except Exception:
        value = 0.0
    return f"""<div class="progress-wrap"><div class="progress-label"><span>{label}</span><span>{value:.0f}%</span></div><div class="progress-bar-bg"><div class="progress-bar-fill" style="width:{value}%"></div></div></div>"""


def rank_badge(rank: int) -> str:
    css = {1: "rank-1", 2: "rank-2", 3: "rank-3"}.get(rank, "rank-other")
    return f'<span class="rank-badge {css}">#{rank}</span>'


def skill_tags(skills: list, tag_class: str) -> str:
    tags = "".join(f'<span class="skill-tag {tag_class}">{skill}</span>' for skill in skills)
    return f'<div class="skills-wall">{tags}</div>'


st.markdown(
    """
<div class="hero">
    <div class="eyebrow">Resume screening</div>
    <h1 class="hero-title">Create a sharper <span>candidate shortlist</span>.</h1>
    <p class="hero-copy">Define the role once, send it to your existing n8n workflow, and review ranked candidates in a cleaner recruiter-friendly dashboard.</p>
    <div class="hero-pills">
        <div class="hero-pill"><strong>n8n connected</strong><span>Resumes are fetched from Google Drive automatically.</span></div>
        <div class="hero-pill"><strong>Explainable scoring</strong><span>Compare fit, skill coverage, and experience side by side.</span></div>
        <div class="hero-pill"><strong>No framework change</strong><span>The app stays on Streamlit with the same webhook flow.</span></div>
    </div>
</div>
""",
    unsafe_allow_html=True,
)

st.markdown(
    f"""
<div class="stats-grid">
    <div class="stat-card"><div class="stat-label">Workflow target</div><div class="stat-value">n8n webhook</div><div class="stat-meta">Current endpoint remains unchanged.</div></div>
    <div class="stat-card"><div class="stat-label">Resume source</div><div class="stat-value">Google Drive</div><div class="stat-meta">Candidate files are fetched by automation.</div></div>
    <div class="stat-card"><div class="stat-label">Review mode</div><div class="stat-value">Leaderboard</div><div class="stat-meta">Quick scan first, detailed reports below.</div></div>
    <div class="stat-card"><div class="stat-label">Environment</div><div class="stat-value">Streamlit UI</div><div class="stat-meta">{N8N_WEBHOOK_URL}</div></div>
</div>
""",
    unsafe_allow_html=True,
)

left_col, right_col = st.columns([1.15, 0.95], gap="large")

with left_col:
    st.markdown('<div class="panel"><div class="section-kicker">Role setup</div><h2 class="section-title">Job description and screening criteria</h2><p class="section-copy">Capture the core responsibilities, required skills, and hiring thresholds before triggering the workflow.</p></div>', unsafe_allow_html=True)
    job_title = st.text_input("Job Title *", placeholder="Senior Python Developer")
    job_description = st.text_area("Job Description", placeholder="Paste the role scope, responsibilities, and expectations here...", height=180)
    required_skills = st.text_input("Required Skills *", placeholder="Python, FastAPI, PostgreSQL, Docker")

with right_col:
    st.markdown('<div class="panel"><div class="section-kicker">Supporting filters</div><h2 class="section-title">Preferred signals</h2><p class="section-copy">These values help the ranking feel more targeted while keeping the same backend behavior.</p></div>', unsafe_allow_html=True)
    preferred_skills = st.text_input("Preferred Skills", placeholder="Kubernetes, Terraform, React")
    sub_left, sub_right = st.columns(2, gap="medium")
    with sub_left:
        min_experience = st.number_input("Min Experience (years)", min_value=0, max_value=30, value=2)
    with sub_right:
        education = st.multiselect("Education", ["B.Tech", "M.Tech", "MBA", "BCA", "MCA", "PhD", "Diploma", "B.Sc"])

st.markdown('<div class="panel"><div class="section-kicker">Submission</div><h2 class="section-title">Trigger ranking workflow</h2><p class="section-copy">When you submit, the app sends the job description to n8n. The workflow pulls resumes from Drive, scores them, and returns ranked candidates here.</p></div>', unsafe_allow_html=True)
rank_btn = st.button("Rank candidates", use_container_width=True)


if rank_btn:
    if not job_title or not required_skills:
        st.warning("Please fill in Job Title and Required Skills.")
        st.stop()

    jd_payload = {
        "job_title": job_title,
        "job_description": job_description,
        "required_skills": required_skills,
        "preferred_skills": preferred_skills,
        "min_experience": str(min_experience),
        "education": ",".join(education),
    }

    with st.spinner("Fetching resumes from Drive and ranking candidates..."):
        try:
            response = requests.post(N8N_WEBHOOK_URL, json=jd_payload, timeout=300)
            response.raise_for_status()
            api_result = response.json()
        except requests.exceptions.ConnectionError:
            st.error(
                f"Cannot connect to n8n at `{N8N_WEBHOOK_URL}`.\n\n"
                "Make sure the workflow is active and the webhook URL is correct."
            )
            st.stop()
        except requests.exceptions.Timeout:
            st.error("The request timed out. Check the n8n execution logs.")
            st.stop()
        except requests.exceptions.HTTPError:
            st.error(f"n8n returned HTTP {response.status_code}: {response.text[:300]}")
            st.stop()
        except Exception as exc:
            st.error(f"Unexpected error: {exc}")
            st.stop()

    candidates = api_result.get("candidates", [])
    if not candidates:
        st.warning("No candidates were returned. Check the Drive folder and the n8n workflow output.")
        st.stop()

    top_candidate = candidates[0]
    avg_score = sum(candidate["score_breakdown"]["final_score"] for candidate in candidates) / len(candidates)
    strong_matches = sum(1 for candidate in candidates if "strong" in candidate["fit_category"].lower())

    st.markdown(
        f"""
<div class="summary-shell">
    <div class="summary-grid">
        <div>
            <div class="section-kicker">Results</div>
            <h2 class="section-title">Shortlist ready for review</h2>
            <p class="section-copy">{len(candidates)} candidate(s) processed for <strong>{job_title}</strong>. Start with the leaderboard, then open each report for deeper screening context.</p>
        </div>
        <div class="metric-card"><div class="metric-label">Top candidate</div><div class="metric-value">{top_candidate['name']}</div><div class="metric-foot">{top_candidate['score_breakdown']['final_score']:.0f}/100 score</div></div>
        <div class="metric-card"><div class="metric-label">Average score</div><div class="metric-value">{avg_score:.0f}/100</div><div class="metric-foot">Across returned candidates</div></div>
        <div class="metric-card"><div class="metric-label">Strong fits</div><div class="metric-value">{strong_matches}</div><div class="metric-foot">Marked as strong match</div></div>
    </div>
</div>
""",
        unsafe_allow_html=True,
    )

    rows_html = ""
    for candidate in candidates:
        rows_html += f"""
        <tr>
            <td>{rank_badge(candidate['rank'])}</td>
            <td><strong style="color:#f4f8fd">{candidate['name']}</strong><br><span style="color:#8da3bf;font-size:0.8rem">{candidate['filename']}</span></td>
            <td><strong style="color:#ffffff">{candidate['score_breakdown']['final_score']:.0f}</strong><span style="color:#8da3bf"> /100</span></td>
            <td>{fit_badge(candidate['fit_category'])}</td>
            <td>{candidate['experience_summary']['experience_status']}</td>
            <td>{candidate['skill_breakdown']['required_skills_match_percent']}</td>
        </tr>
        """

    st.markdown(
        f"""
<div class="table-shell">
    <div class="section-kicker">Leaderboard</div>
    <h2 class="section-title">Candidate overview</h2>
    <table class="summary-table">
        <thead>
            <tr><th>Rank</th><th>Candidate</th><th>Score</th><th>Fit</th><th>Experience</th><th>Skills match</th></tr>
        </thead>
        <tbody>{rows_html}</tbody>
    </table>
</div>
""",
        unsafe_allow_html=True,
    )

    st.markdown('<div style="height:1.2rem"></div>', unsafe_allow_html=True)
    st.markdown('<div class="section-kicker">Detailed reports</div><h2 class="section-title">Candidate breakdown</h2><p class="section-copy">Open a candidate to review score drivers, skills coverage, and recruiter insight.</p>', unsafe_allow_html=True)

    for candidate in candidates:
        rank = candidate["rank"]
        score = candidate["score_breakdown"]
        experience = candidate["experience_summary"]
        skills = candidate["skill_breakdown"]

        with st.expander(f"#{rank}  {candidate['name']}  |  {score['final_score']:.0f}/100  |  {candidate['fit_category']}", expanded=(rank == 1)):
            score_col, info_col = st.columns([1, 2.1], gap="large")

            with score_col:
                st.markdown(f'<div class="score-card"><div class="score-number">{score["final_score"]:.0f}</div><div class="score-label">Final score</div><div style="margin-top:0.9rem">{fit_badge(candidate["fit_category"])}</div></div>', unsafe_allow_html=True)

            with info_col:
                st.markdown(f'<div style="font-family:Space Grotesk,sans-serif;font-size:1.45rem;font-weight:700;color:#f4f8fd;margin-bottom:0.5rem">{rank_badge(rank)}{candidate["name"]}</div>', unsafe_allow_html=True)
                st.markdown(f'<div class="section-copy" style="margin-bottom:0.4rem">{candidate["email"]} | {candidate["phone"]}</div>', unsafe_allow_html=True)
                st.markdown(progress_bar("Required skills match", skills["required_skills_match_percent"]), unsafe_allow_html=True)
                st.markdown(progress_bar("Preferred skills match", skills["preferred_skills_match_percent"]), unsafe_allow_html=True)

            left, right = st.columns(2, gap="large")

            with left:
                st.markdown('<div class="section-kicker">Experience</div><h3 class="section-title">Snapshot</h3>', unsafe_allow_html=True)
                st.markdown(
                    f"""
<div class="exp-grid">
    <div class="exp-card"><div class="exp-label">Required</div><div class="exp-value">{experience['required_experience']}</div></div>
    <div class="exp-card"><div class="exp-label">Found</div><div class="exp-value">{experience['relevant_experience_found']}</div></div>
    <div class="exp-card"><div class="exp-label">Status</div><div class="exp-value">{experience['experience_status']}</div></div>
</div>
""",
                    unsafe_allow_html=True,
                )
                st.markdown('<div style="height:0.9rem"></div>', unsafe_allow_html=True)
                st.markdown('<div class="section-kicker">Matched skills</div>', unsafe_allow_html=True)
                st.markdown(skill_tags(candidate["matched_skills"], "skill-matched"), unsafe_allow_html=True)
                st.markdown('<div style="height:0.9rem"></div>', unsafe_allow_html=True)
                st.markdown('<div class="section-kicker">Missing skills</div>', unsafe_allow_html=True)
                if candidate["missing_required_skills"]:
                    st.markdown(skill_tags(candidate["missing_required_skills"], "skill-missing"), unsafe_allow_html=True)
                else:
                    st.success("All required skills matched.")

            with right:
                st.markdown('<div class="section-kicker">Strengths</div><h3 class="section-title">Key highlights</h3>', unsafe_allow_html=True)
                strengths_html = "".join(f'<div class="strength-item">{strength}</div>' for strength in candidate["key_strengths"])
                st.markdown(f'<div class="strength-list">{strengths_html}</div>', unsafe_allow_html=True)
                st.markdown('<div style="height:0.9rem"></div>', unsafe_allow_html=True)
                st.markdown('<div class="section-kicker">Recruiter insight</div>', unsafe_allow_html=True)
                st.markdown(f'<div class="insight-box">{candidate["recruiter_insight"]}</div>', unsafe_allow_html=True)

                with st.expander("Score breakdown detail"):
                    st.markdown(
                        f"""
| Metric | Score |
|---|---|
| Required Skills | `{score['required_pct']}%` |
| Preferred Skills | `{score['preferred_pct']}%` |
| Education | `{score['degree_score']}%` |
| Final Score | `{score['final_score']}` |
"""
                    )
                    if score["matched_education"]:
                        st.markdown(f"**Matched Education:** {', '.join(score['matched_education'])}")
                    if score["missing_preferred"]:
                        st.markdown(f"**Missing Preferred Skills:** {', '.join(score['missing_preferred'])}")
