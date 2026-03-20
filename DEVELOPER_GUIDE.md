# Resume-Screening Developer Guide

## 1. What This Project Does

This project is an AI-assisted resume screening system.

At a high level, it:

1. accepts a job profile from the frontend,
2. accepts one or more uploaded resumes,
3. extracts structured and unstructured text from each resume,
4. computes deterministic skill and education matching scores,
5. sends the JD plus parsed resume content to Gemini for recruiter-style interpretation,
6. merges rule-based scoring with LLM output,
7. ranks all candidates by final score,
8. shows the ranked output in a Streamlit dashboard.

The system is split into three main areas:

- `frontend/`: Streamlit UI
- `api/`: FastAPI service layer
- `backend/`: business logic for JD parsing, resume parsing, scoring, and LLM analysis


## 2. Architecture Overview

### Main production-style flow used by the current UI

`frontend/app.py`
-> `POST /api/rank`
-> `api/routers/rank.py`
-> `backend/jd.py`
-> `backend/parser.py`
-> `backend/score.py`
-> `backend/llm.py`
-> ranked response
-> Streamlit results UI

### Alternate n8n-oriented flow

There is also an alternate API entrypoint in `api/main1.py`.

That file supports:

- `POST /api/extract-text`
- `POST /api/score-resume`
- `POST /api/rank`

This exists for a workflow where n8n orchestrates resume extraction and ranking in steps instead of using the single router-based API path.

### Important startup detail

`run.bat` currently starts:

- backend: `uvicorn api.main1:app --reload --port 8000`
- frontend: `streamlit run frontend/app.py`

So in actual local startup, the project uses `api.main1:app`, not `api.main:app`.

That matters because:

- `api.main.py` is the cleaner router-based FastAPI app
- `api.main1.py` is the single-file API variant with explicit n8n endpoints


## 3. Repository Structure

```text
Resume-Screening/
├── api/
│   ├── main.py
│   ├── main1.py
│   ├── dependencies.py
│   ├── schemas.py
│   └── routers/
│       ├── health.py
│       └── rank.py
├── backend/
│   ├── __init__.py
│   ├── jd.py
│   ├── parser.py
│   ├── score.py
│   └── llm.py
├── frontend/
│   ├── app.py
│   └── n8n.py
├── requirements.txt
├── run.bat
└── readme.md
```


## 4. End-to-End Pipeline

## 4.1 User interaction

The user opens the Streamlit app in `frontend/app.py`.

They provide:

- `job_title`
- `job_description`
- `required_skills`
- `preferred_skills`
- `min_experience`
- `education`
- one or more resume files

The frontend submits these as multipart form data to:

- `POST {API_BASE_URL}/api/rank`


## 4.2 API request handling

The request is received in:

- router version: `api/routers/rank.py`
- alternate single-file version: `api/main1.py`

Core validation performed:

- `job_title` must be non-empty
- `required_skills` must be non-empty
- at least one resume must be uploaded

For each file:

1. save uploaded file to a temp path,
2. parse it with Docling,
3. compute deterministic score using rule-based logic,
4. call Gemini to generate structured recruiter analysis,
5. merge both outputs into a `CandidateResultResponse`,
6. delete the temp file.

After all files are processed:

1. candidates are sorted by `score_breakdown.final_score`,
2. rank numbers are assigned,
3. the API returns a `RankResponse`.


## 4.3 Job description normalization

Handled by:

- `backend/jd.py`

### Main function

- `extract_jd_profile(...)`

### What it does

It converts UI form inputs into a normalized JD dictionary.

It does not rely only on free-text parsing. It uses:

- structured UI fields directly,
- comma-separated skills parsing,
- limited extraction from free-text JD text.

### Output fields created

- `job_title`
- `min_experience_years`
- `education_requirement`
- `required_skills`
- `preferred_skills`
- `location`
- `duration_months`
- `raw_jd`

### Helper behavior

- `parse_skills_from_ui()` normalizes comma-separated skills to lowercase unique tokens
- `extract_location()` looks for `remote`, `onsite`, `hybrid`
- `extract_duration()` looks for month counts like `6 months`


## 4.4 Resume parsing

Handled by:

- `backend/parser.py`

### Main function

- `parse_with_docling(tmp_path)`

### Current behavior

It uses Docling's `DocumentConverter` to parse the uploaded file.

It then:

1. converts the document to a dict,
2. pulls the `texts` field,
3. extracts the actual text strings,
4. returns a `list` of text blocks.

Important note:

- the parser returns a list of text segments, not one single string
- downstream code usually joins this list into a single lowercase text blob for scoring


## 4.5 Deterministic scoring engine

Handled by:

- `backend/score.py`

This is the main rule-based matching engine.

### Responsibilities

- normalize skill names,
- handle aliases and abbreviations,
- check skill presence in resume text,
- optionally use semantic similarity if transformer dependencies are installed,
- compute required and preferred skill percentages,
- compute education score,
- calculate weighted final score.

### Skill alias system

The file contains a large `SKILL_ALIASES` map.

Examples:

- `machine learning` <-> `ml`
- `natural language processing` <-> `nlp`
- `fastapi` <-> `fast api`
- `postgresql` <-> `postgres`
- `amazon web services` <-> `aws`

This alias system is one of the most important pieces in the pipeline because it reduces false misses caused by wording differences.

### Matching order

`skill_present()` tries these methods in sequence:

1. alias-aware exact phrase matching
2. regex boundary matching
3. fuzzy matching with RapidFuzz
4. semantic similarity using `sentence-transformers/all-MiniLM-L6-v2` if available

It returns:

- whether a skill matched
- which form matched
- which method matched

This `match_method` data is returned in the API response and is useful for debugging model behavior.

### Education scoring

The scoring engine looks for education requirements from the JD inside the joined resume text.

Current logic:

- if no education requirement is provided, score defaults to `100`
- otherwise score is based on fraction of matched education items

### Final score formula

```text
Final Score =
  (required_pct * 0.60)
+ (preferred_pct * 0.25)
+ (education_score * 0.15)
```

### Important implementation note

Experience is not directly included in the deterministic score formula.

Instead:

- experience appears in the LLM-generated report,
- fit category and narrative can be influenced by LLM interpretation.

So the system has a hybrid behavior:

- deterministic score for ranking,
- LLM reasoning for recruiter-friendly interpretation.


## 4.6 LLM analysis

Handled by:

- `backend/llm.py`

### Model provider

- `langchain_google_genai.ChatGoogleGenerativeAI`
- model name: `gemini-2.5-flash`

### Structured output

The code binds the model to a Pydantic schema:

- `Report`

Nested models:

- `ExperienceSummary`
- `SkillBreakdown`

This is important because it keeps LLM output shape stable and reduces post-processing complexity.

### Main function

- `compare_with_agent(jd_dict, resume_list)`

### Prompt strategy

The LLM receives:

- structured JD profile
- parsed resume content
- deterministic result from `calculate_match()`

The prompt explicitly tells the model:

- use pre-calculated scores as-is
- do not recalculate them
- extract candidate identity fields
- summarize fit, strengths, gaps, and recruiter insight

### What the LLM adds

The LLM is responsible for:

- candidate `name`
- `email`
- `phone`
- `overall_match_score`
- `fit_category`
- `experience_summary`
- `matched_skills`
- `missing_required_skills`
- `key_strengths`
- `skill_breakdown`
- `recruiter_insight`

This means the final API response is a merge of:

- deterministic score engine output
- structured LLM extraction and summarization


## 5. API Layer Details

## 5.1 `api/main.py`

This is the modular FastAPI app.

Responsibilities:

- app initialization
- logging
- CORS configuration
- router registration
- root endpoint metadata

Routers included:

- `health.router`
- `rank.router` under `/api`


## 5.2 `api/routers/health.py`

Provides:

- `GET /health`

Returns:

- service status
- UTC timestamp
- service name


## 5.3 `api/routers/rank.py`

This is the main router-based implementation of `POST /api/rank`.

Core flow:

1. validate form data and files
2. build JD profile
3. loop over each uploaded resume
4. save temp file
5. parse with Docling
6. score with `calculate_match`
7. analyze with `compare_with_agent`
8. build Pydantic response object
9. cleanup temp file
10. sort by `final_score`
11. assign rank
12. return `RankResponse`

Partial failures:

- if some resumes fail, others can still succeed
- only when all resumes fail does the endpoint raise HTTP 500


## 5.4 `api/main1.py`

This is the alternate single-file API.

It exists primarily for n8n-based orchestration.

Key endpoints:

- `GET /health`
- `POST /api/extract-text`
- `POST /api/score-resume`
- `POST /api/rank`

### Why this file exists

The n8n workflow can:

1. extract text from each file separately,
2. score each parsed resume separately,
3. rank the results inside n8n after all items are processed.

This gives more workflow flexibility than the single `POST /api/rank` endpoint.


## 5.5 `api/dependencies.py`

Contains:

- `save_upload_to_temp(file)`

This is a shared utility to persist uploaded files to disk before Docling processes them.


## 5.6 `api/schemas.py`

This file defines the public API contract.

Important response models:

- `ExperienceSummaryResponse`
- `SkillBreakdownResponse`
- `ScoreBreakdownResponse`
- `CandidateResultResponse`
- `RankResponse`

These models are useful for:

- response validation
- Swagger docs
- preserving frontend/backend contract clarity


## 6. Frontend Layer

## 6.1 `frontend/app.py`

This is the current Streamlit frontend used with the FastAPI backend.

Responsibilities:

- render JD form
- accept resume uploads
- send request to `/api/rank`
- display ranked results
- style the dashboard

### Current UX shape

- branded header
- screening tab
- results tab
- leaderboard view
- candidate detail view

### Request format

The frontend sends:

- job fields as multipart form data
- resume files under `resumes`

### Error handling

The UI shows explicit messages for:

- missing required fields
- missing uploaded files
- backend connection failure
- API timeout
- API HTTP errors


## 6.2 `frontend/n8n.py`

This is an alternate Streamlit frontend that posts the JD to an n8n webhook instead of directly uploading resumes to FastAPI.

This variant is useful when:

- resumes are managed in Google Drive,
- n8n is used as orchestration,
- extraction and ranking are delegated to the workflow.


## 7. Data Contract Returned To Frontend

For each candidate, the frontend receives:

- file metadata
- candidate identity info
- LLM fit interpretation
- deterministic score breakdown
- skill coverage
- recruiter insight
- final rank

Important nested sections:

- `experience_summary`
- `skill_breakdown`
- `score_breakdown`

The frontend uses these to populate:

- table leaderboard
- progress bars
- detail cards
- strengths and insight sections


## 8. Runtime Dependencies and What They Do

Important packages from `requirements.txt`:

- `fastapi`, `uvicorn`, `python-multipart`: API layer
- `streamlit`: frontend UI
- `docling`: resume parsing
- `rapidfuzz`: fuzzy skill matching
- `langchain`, `langchain-core`, `langchain-google-genai`, `google-genai`: Gemini integration
- `transformers`, `torch`: optional semantic skill matching fallback
- `python-dotenv`: environment variable loading
- `pydantic`: schema validation


## 9. Environment Configuration

The project currently expects API keys via `.env`.

Important note for any new developer:

- do not commit real API keys
- rotate any keys that have already been exposed
- prefer a single clearly named variable instead of multiple historical keys

Based on current code:

- `backend/llm.py` uses `GOOGLE_API_KEY1`
- the README mentions `GOOGLE_API_KEY4`
- `.env` currently contains multiple Google key names

Recommended cleanup:

1. standardize on one variable such as `GOOGLE_API_KEY`
2. update `backend/llm.py` to read only that variable
3. remove old key variants from `.env.example`


## 10. Real Execution Flow For Local Development

Current local launcher:

- `run.bat`

What it does:

1. activates `venv` if present
2. starts backend with `uvicorn api.main1:app --reload --port 8000`
3. starts frontend with `streamlit run frontend/app.py`

This means local development currently assumes:

- frontend talks to `http://localhost:8000`
- backend exposes `/api/rank`


## 11. Developer Onboarding Path

If a new developer joins the project, the fastest way to understand it is:

1. Start with `frontend/app.py`
2. Follow the request to `POST /api/rank`
3. Read `api/routers/rank.py`
4. Inspect `backend/jd.py`
5. Inspect `backend/parser.py`
6. Inspect `backend/score.py`
7. Inspect `backend/llm.py`
8. Check `api/schemas.py` for response structure

That order matches the actual request lifecycle.


## 12. Common Modification Points

### If you want to change scoring weights

Edit:

- `backend/score.py`

Look for:

- `final_score = (required_pct * 0.60) + ...`


### If you want to add more synonyms or abbreviations

Edit:

- `backend/score.py`

Look for:

- `SKILL_ALIASES`


### If you want to improve JD extraction

Edit:

- `backend/jd.py`


### If you want to improve parsing quality

Edit:

- `backend/parser.py`


### If you want to change recruiter-style output or structured fields

Edit:

- `backend/llm.py`
- `api/schemas.py`

Keep both aligned when changing output fields.


### If you want to change API response shape

Edit:

- `api/schemas.py`
- `api/routers/rank.py`
- frontend rendering in `frontend/app.py`


### If you want to change the UI only

Edit:

- `frontend/app.py`


## 13. Known Design/Implementation Gaps

These are important for future developers to know.

### 1. Dual API entrypoints

There are two backend app entrypoints:

- `api/main.py`
- `api/main1.py`

This can confuse developers.

Recommendation:

- choose one main app path,
- keep the other only if genuinely needed for n8n orchestration.


### 2. Multiple environment variable names for Google keys

This is easy to misconfigure and should be normalized.


### 3. Experience is not part of deterministic score formula

It influences interpretation through the LLM, but not the explicit weighted score in `backend/score.py`.

If the product should enforce experience gaps numerically, the score formula should be extended.


### 4. Parser output shape is loose

`parse_with_docling()` returns a list of text chunks.

That works, but a future refactor may want:

- a typed resume document object
- normalized sections
- explicit raw text string plus metadata


### 5. Semantic matching is optional

If `torch` and `transformers` are unavailable, the code falls back to alias/regex/fuzzy only.

This is acceptable, but should be understood during debugging.


## 14. Suggested Future Improvements

- Standardize on one API entrypoint
- Standardize one environment variable for Gemini credentials
- Add `.env.example` without secrets
- Add tests for `extract_jd_profile()` and `calculate_match()`
- Add typed parser output instead of raw list of text blocks
- Add explicit experience contribution into numeric scoring if required
- Add request/response logging for debugging candidate mismatches
- Add a persistent storage layer if ranking history is needed


## 15. Mental Model For New Developers

This project is best understood as a hybrid ranking system:

- deterministic scoring decides measurable fit,
- Gemini adds human-readable recruiter interpretation,
- FastAPI exposes the service,
- Streamlit provides the operator dashboard,
- n8n support exists as an alternate orchestration mode.

If you keep that mental model in mind, most files in the repo become straightforward to navigate.
