# 🤖 AI Resume Ranker

An automated resume screening and candidate matching system powered by **Google Gemini 2.5 Flash** and **Docling**. Upload multiple resumes alongside a job description and get AI-ranked candidates with explainable scores, skill gap analysis, and recruiter-ready insights — instantly.

---

## 📸 Overview

```
Resume (PDF/DOCX/TXT)  ──┐
Resume (PDF/DOCX/TXT)  ──┤──► Docling Parser ──► Skill Scorer ──► Gemini LLM ──► Ranked Candidates
Resume (PDF/DOCX/TXT)  ──┘
          ▲
    Job Description (form fields)
```

---

## ✨ Features

- **Multi-format Resume Ingestion** — PDF, DOCX, and TXT supported via Docling
- **Smart Skill Matching** — Fuzzy + alias-based matching handles abbreviations (e.g., `NLP` ↔ `Natural Language Processing`, `ML` ↔ `Machine Learning`)
- **Weighted Scoring Engine** — Required skills (60%), Preferred skills (25%), Education (15%)
- **AI Recruiter Reports** — Structured insights via Gemini 2.5 Flash with validated Pydantic output
- **Ranked Output** — Candidates sorted by final match score with rank positions
- **REST API** — FastAPI backend with auto-generated Swagger docs
- **Explainable Results** — Matched/missing skills, experience gaps, fit categories

---

## 🗂️ Project Structure

```
├── api/
│   ├── main.py               # FastAPI app entry point
│   ├── schemas.py            # Pydantic request/response models
│   ├── dependencies.py       # Shared utilities (temp file handling)
│   └── routers/
│       ├── health.py         # GET /health
│       └── rank.py           # POST /api/rank
├── backend/
│   ├── jd.py                 # Job description profile builder
│   ├── parser.py             # Resume parser using Docling
│   ├── score.py              # Skill & education matching engine
│   └── llm.py                # Gemini LLM integration (structured output)
├── app.py                    # Streamlit frontend (optional)
├── .env                      # Environment variables (not committed)
├── requirements.txt
└── README.md
```

---

## 🚀 Getting Started

### 1. Clone the Repository

```bash
git clone https://github.com/your-username/ai-resume-ranker.git
cd ai-resume-ranker
```

### 2. Create a Virtual Environment

```bash
python -m venv venv

# Windows
venv\Scripts\activate

# macOS / Linux
source venv/bin/activate
```

### 3. Install Dependencies

```bash
pip install -r requirements.txt
```

### 4. Set Up Environment Variables

Create a `.env` file in the project root:

```env
GOOGLE_API_KEY4=your_google_gemini_api_key_here
```

> Get your Gemini API key from [Google AI Studio](https://aistudio.google.com/app/apikey).

---

## 📦 Requirements

```txt
# ── Build tools (upgrade first) ───────────────
setuptools>=80.0.0
wheel>=0.45.0

# ── API ───────────────────────────────────────
fastapi>=0.115.0
uvicorn[standard]>=0.34.0
python-multipart>=0.0.20

# ── Streamlit ─────────────────────────────────
streamlit>=1.45.0
pyarrow>=20.0.0

# ── LangChain ─────────────────────────────────
langchain>=0.3.0
langchain-core>=0.3.0
langchain-google-genai>=4.1.3

# ── Google GenAI SDK (required by langchain-google-genai 4.x) ─
google-genai>=1.0.0

# ── Other ─────────────────────────────────────
python-dotenv>=1.1.0
numpy>=2.0.0
scikit-learn>=1.6.0
rapidfuzz>=3.12.0
requests>=2.32.0
pydantic>=2.0.0
docling
```

> **Note:**
> - Python **3.10+** is required.
> - `langchain-google-genai` **4.x** uses the consolidated `google-genai` SDK — the legacy `google-ai-generativelanguage` SDK is no longer needed.
> - Docling may require additional system dependencies for PDF processing. See the [Docling docs](https://github.com/DS4SD/docling) for platform-specific setup.

---

## ▶️ Running the API

```bash
uvicorn api.main:app --reload --port 8000
```

The API will be available at:

| URL | Description |
|-----|-------------|
| `http://localhost:8000/docs` | Interactive Swagger UI |
| `http://localhost:8000/redoc` | ReDoc documentation |
| `http://localhost:8000/health` | Health check |
| `http://localhost:8000/api/rank` | Resume ranking endpoint |

---

## 🔌 API Reference

### `POST /api/rank` — Rank Candidates

Accepts `multipart/form-data` with JD fields and resume files.

**Form Fields:**

| Field | Type | Required | Description |
|-------|------|----------|-------------|
| `job_title` | string | ✅ | e.g., `AI Engineer` |
| `required_skills` | string | ✅ | Comma-separated: `Python,FastAPI,SQL` |
| `job_description` | string | ❌ | Full free-text JD |
| `preferred_skills` | string | ❌ | Comma-separated: `TensorFlow,PyTorch` |
| `min_experience` | integer | ❌ | Minimum years (default: `0`) |
| `education` | string | ❌ | Comma-separated: `B.Tech,M.Tech` |
| `resumes` | file(s) | ✅ | One or more PDF/DOCX/TXT files |

**Example Request (cURL):**

```bash
curl -X POST http://localhost:8000/api/rank \
  -F "job_title=AI Engineer" \
  -F "required_skills=Python,Machine Learning,FastAPI" \
  -F "preferred_skills=PyTorch,Docker" \
  -F "min_experience=2" \
  -F "education=B.Tech,M.Tech" \
  -F "resumes=@resume1.pdf" \
  -F "resumes=@resume2.pdf"
```

**Example Response:**

```json
{
  "job_title": "AI Engineer",
  "total": 2,
  "candidates": [
    {
      "rank": 1,
      "filename": "resume1.pdf",
      "name": "Jane Doe",
      "email": "jane@example.com",
      "phone": "+91-9876543210",
      "overall_match_score": "82%",
      "fit_category": "Strong Fit",
      "matched_skills": ["python", "machine learning", "fastapi"],
      "missing_required_skills": [],
      "key_strengths": ["Strong ML background", "3 years FastAPI experience"],
      "experience_summary": {
        "required_experience": "2 years as AI Engineer",
        "relevant_experience_found": "3 years as AI Engineer",
        "experience_status": "Met"
      },
      "skill_breakdown": {
        "required_skills_match_percent": "100%",
        "preferred_skills_match_percent": "50%"
      },
      "score_breakdown": {
        "required_pct": 100.0,
        "preferred_pct": 50.0,
        "degree_score": 100.0,
        "final_score": 87.5,
        "matched_required": ["python", "machine learning", "fastapi"],
        "matched_preferred": ["pytorch"],
        "missing_required": [],
        "missing_preferred": ["docker"],
        "matched_education": ["B.Tech"]
      },
      "recruiter_insight": "Jane is an excellent fit for the AI Engineer role..."
    }
  ]
}
```

### `GET /health` — Health Check

```bash
curl http://localhost:8000/health
```

```json
{
  "status": "ok",
  "timestamp": "2025-01-01T12:00:00.000000",
  "service": "AI Resume Ranker API"
}
```

---

## ⚙️ Scoring Logic

The final candidate score is a weighted combination of three dimensions:

```
Final Score = (Required Skills % × 0.60)
            + (Preferred Skills % × 0.25)
            + (Education Score % × 0.15)
```

**Fit Categories:**

| Score Range | Category |
|-------------|----------|
| 80 – 100% | 🟢 Strong Fit |
| 60 – 79% | 🔵 Good Fit |
| 40 – 59% | 🟡 Moderate Fit |
| < 40% | 🔴 Weak Fit |

### Skill Matching Strategy

Skills are matched using a three-tier approach to maximize recall:

1. **Direct substring match** — exact string present in resume text
2. **Word boundary regex** — prevents false partial matches (e.g., `ai` matching `mail`)
3. **Fuzzy matching** — `rapidfuzz` partial ratio > 88% for multi-word skills only

An extensive alias map handles 60+ common tech abbreviation pairs out of the box:

| JD Skill | Also Matches In Resume |
|----------|------------------------|
| `NLP` | `Natural Language Processing` |
| `ML` | `Machine Learning` |
| `CV` | `Computer Vision` |
| `k8s` | `Kubernetes` |
| `RAG` | `Retrieval Augmented Generation` |
| `scikit-learn` | `sklearn`, `scikit` |
| `PyTorch` | `torch` |
| ... | 55+ more pairs |

---

## 🧠 LLM Integration

The system uses **Gemini 2.5 Flash** via `langchain-google-genai` **4.x** with structured output bound directly to a Pydantic `Report` model — ensuring consistent, validated responses with zero JSON parsing errors.

> **SDK Note:** `langchain-google-genai` 4.0+ uses the consolidated `google-genai` SDK (replacing the deprecated `google-ai-generativelanguage`). `with_structured_output()` now defaults to `method="json_schema"` for native structured outputs.

The LLM handles:
- Extracting candidate contact info (name, email, phone)
- Calculating experience relevance from date ranges in the resume
- Writing professional 3–5 sentence recruiter insights
- Classifying the fit category based on combined skills + experience

> Pre-calculated scores from `score.py` are passed as context so the LLM never recalculates them — keeping scoring **deterministic and reproducible**.

---

## 🛠️ Development Tips

**Run with hot-reload:**
```bash
uvicorn api.main:app --reload --port 8000
```

**Test interactively:**
Open `http://localhost:8000/docs` in your browser to use the built-in Swagger UI — upload resumes and test all endpoints without writing any code.

**Extend skill aliases:**
Add new abbreviation pairs to the `SKILL_ALIASES` dict in `backend/score.py` to improve matching for your domain.

---

## 🤝 Contributing

Pull requests are welcome! For major changes, please open an issue first to discuss what you'd like to change.

1. Fork the repository
2. Create your feature branch (`git checkout -b feature/amazing-feature`)
3. Commit your changes (`git commit -m 'Add amazing feature'`)
4. Push to the branch (`git push origin feature/amazing-feature`)
5. Open a Pull Request

---

## 📄 License

This project is licensed under the MIT License. See [LICENSE](LICENSE) for details.

---

## 🙌 Acknowledgements

- [Docling](https://github.com/DS4SD/docling) — Intelligent document parsing
- [Google Gemini](https://ai.google.dev/) — AI-powered candidate analysis
- [LangChain](https://www.langchain.com/) — LLM integration framework
- [FastAPI](https://fastapi.tiangolo.com/) — High-performance API framework
- [RapidFuzz](https://github.com/maxbachmann/RapidFuzz) — Fuzzy string matching