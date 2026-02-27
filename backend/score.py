# from rapidfuzz import fuzz


# def skill_present(skill, resume_text):
#     skill = skill.lower().strip()

#     # 1️⃣ Direct containment
#     if skill in resume_text:
#         return True

#     # 2️⃣ Word boundary check (avoids partial wrong matches)
#     words = resume_text.split()
#     if skill in words:
#         return True

#     # 3️⃣ Fuzzy partial match
#     if fuzz.partial_ratio(skill, resume_text) > 85:
#         return True

#     return False

# def calculate_match(jd_dict, resume_list):
#     matched_education=[]
#     text = " ".join(resume_list)
#     for degree in jd_dict["education_requirement"]:
#         if degree in text:
#             matched_education.append(degree)
        


#     resume_text = " ".join(resume_list).lower()

#     required = [s.lower().strip() for s in jd_dict.get("required_skills", [])]
#     preferred = [s.lower().strip() for s in jd_dict.get("preferred_skills", [])]

#     matched_required = []
#     matched_preferred = []

#     for skill in required:
#         if skill_present(skill, resume_text):
#             matched_required.append(skill)

#     for skill in preferred:
#         if skill_present(skill, resume_text):
#             matched_preferred.append(skill)

#     count=sum(1 for degree in jd_dict["education_requirement"] if degree in text)
#     required_pct = (len(matched_required) / len(required)) * 100 if required else 0
#     preferred_pct = (len(matched_preferred) / len(preferred)) * 100 if preferred else 0
#     score=count/len(jd_dict["education_requirement"])*100
#     final_score = (required_pct * 0.6) + (preferred_pct * 0.3) + (score * 0.1)

#     return {
#         "matched_required": matched_required,
#         "matched_preferred": matched_preferred,
#         "missing_required": list(set(required) - set(matched_required)),
#         "required_pct": round(required_pct, 2), 
#         "preferred_pct": round(preferred_pct, 2),
#         "Degree_Score": round(score, 2),
#         "final_score": round(final_score, 2),
#     }

from rapidfuzz import fuzz
import re

# ─────────────────────────────────────────────────────────────
# ABBREVIATION & SYNONYM MAP
# Add more as needed — keys are canonical names, values are aliases
# ─────────────────────────────────────────────────────────────
SKILL_ALIASES = {
    # AI / ML
    "natural language processing": ["nlp", "natural-language-processing"],
    "computer vision":             ["cv", "computer-vision"],
    "machine learning":            ["ml", "machine-learning"],
    "deep learning":               ["dl", "deep-learning"],
    "reinforcement learning":      ["rl", "reinforcement-learning"],
    "large language model":        ["llm", "llms", "large language models"],
    "generative ai":               ["gen ai", "genai", "generative artificial intelligence"],
    "artificial intelligence":     ["ai"],
    "neural network":              ["nn", "neural networks", "neural net"],
    "convolutional neural network":["cnn", "cnns"],
    "recurrent neural network":    ["rnn", "rnns"],
    "transformer":                 ["transformers", "transformer model"],
    "retrieval augmented generation": ["rag"],
    "object detection":            ["object-detection"],

    # Data
    "structured query language":   ["sql"],
    "nosql":                       ["no-sql", "no sql"],
    "extract transform load":      ["etl"],
    "exploratory data analysis":   ["eda"],
    "data science":                ["ds"],
    "business intelligence":       ["bi"],
    "power bi":                    ["powerbi", "power-bi"],
    "microsoft excel":             ["excel", "ms excel"],

    # Frameworks / Libraries
    "scikit-learn":                ["scikit", "sklearn", "scikit learn"],
    "tensorflow":                  ["tf", "tensor flow"],
    "pytorch":                     ["torch", "py torch"],
    "hugging face":                ["huggingface", "hugging-face", "hf transformers"],
    "langchain":                   ["lang chain", "lang-chain"],
    "opencv":                      ["open cv", "open-cv", "cv2"],
    "xgboost":                     ["xgb", "xg boost"],
    "lightgbm":                    ["lgbm", "light gbm"],
    "fastapi":                     ["fast api", "fast-api"],
    "flask":                       ["flask api"],
    "django":                      ["django rest framework", "drf"],
    "streamlit":                   ["stream lit"],
    "apache spark":                ["spark", "pyspark", "py spark"],
    "apache kafka":                ["kafka"],
    "apache airflow":              ["airflow"],
    "elasticsearch":               ["elastic search", "elastic-search"],

    # Cloud & DevOps
    "amazon web services":         ["aws", "amazon aws"],
    "google cloud platform":       ["gcp", "google cloud"],
    "microsoft azure":             ["azure", "ms azure"],
    "docker":                      ["docker container", "containerization"],
    "kubernetes":                  ["k8s", "kube"],
    "continuous integration":      ["ci", "ci/cd", "cicd"],
    "continuous deployment":       ["cd", "ci/cd", "cicd"],
    "infrastructure as code":      ["iac", "terraform", "pulumi"],

    # Languages
    "python":                      ["py", "python3", "python 3"],
    "javascript":                  ["js", "java script"],
    "typescript":                  ["ts", "type script"],
    "c++":                         ["cpp", "c plus plus"],
    "c#":                          ["csharp", "c sharp"],
    "r programming":               ["r language", "r-lang"],
    "golang":                      ["go", "go lang"],
    "rust":                        ["rust lang"],
    "shell scripting":             ["bash", "shell", "bash scripting"],

    # Databases
    "postgresql":                  ["postgres", "pg"],
    "mongodb":                     ["mongo", "mongo db"],
    "mysql":                       ["my sql"],
    "redis":                       ["redis cache"],
    "sqlite":                      ["sqlite3"],
    "microsoft sql server":        ["mssql", "ms sql", "sql server"],
    "oracle database":             ["oracle db", "oracle"],

    # Other
    "version control":             ["git", "github", "gitlab", "bitbucket"],
    "git":                         ["github", "gitlab", "bitbucket"],
    "rest api":                    ["restful api", "rest", "restful", "api development"],
    "graphql":                     ["graph ql"],
    "agile":                       ["scrum", "kanban", "agile methodology"],
    "object oriented programming": ["oop", "object oriented", "object-oriented"],
    "functional programming":      ["fp", "functional-programming"],
    "microservices":               ["micro services", "micro-services"],
    "natural language toolkit":    ["nltk"],
    "spacy":                       ["spacy nlp"],
    "bert":                        ["bert model", "google bert"],
    "gpt":                         ["gpt-3", "gpt-4", "chatgpt", "openai gpt"],
    "stable diffusion":            ["sd", "stable-diffusion"],
    "mlops":                       ["ml ops", "ml-ops", "machine learning operations"],
    "data visualization":          ["dataviz", "data viz"],
    "matplotlib":                  ["mpl", "pyplot"],
    "seaborn":                     ["sns"],
    "plotly":                      ["plotly dash", "dash"],
    "tableau":                     ["tableau desktop"],
    "linux":                       ["unix", "ubuntu", "centos", "debian"],
}

# Build reverse lookup: alias → canonical
ALIAS_TO_CANONICAL: dict[str, str] = {}
for canonical, aliases in SKILL_ALIASES.items():
    ALIAS_TO_CANONICAL[canonical] = canonical          # canonical maps to itself too
    for alias in aliases:
        ALIAS_TO_CANONICAL[alias.lower().strip()] = canonical


def normalize_skill(skill: str) -> list[str]:
    """
    Given a skill string, return all forms it could appear as in a resume.
    e.g. "NLP" → ["nlp", "natural language processing"]
    e.g. "Natural Language Processing" → ["natural language processing", "nlp"]
    """
    skill_lower = skill.lower().strip()
    forms = {skill_lower}

    # If it maps to a canonical, get all aliases of that canonical
    canonical = ALIAS_TO_CANONICAL.get(skill_lower)
    if canonical:
        forms.add(canonical)
        forms.update(a.lower().strip() for a in SKILL_ALIASES.get(canonical, []))

    return list(forms)


def skill_present(skill: str, resume_text: str) -> tuple[bool, str]:
    """
    Returns (matched: bool, matched_form: str)
    Checks all normalized forms of a skill against the resume text.
    """
    all_forms = normalize_skill(skill)

    for form in all_forms:
        # ── 1. Direct substring match ──────────────────────
        if form in resume_text:
            return True, form

        # ── 2. Word / phrase boundary match ────────────────
        pattern = r'\b' + re.escape(form) + r'\b'
        if re.search(pattern, resume_text):
            return True, form

        # ── 3. Fuzzy match (only for multi-word skills) ─────
        # Single-word fuzzy is too error-prone (e.g. "ai" matching "ail")
        if len(form.split()) > 1 and fuzz.partial_ratio(form, resume_text) > 88:
            return True, form

    return False, ""


def calculate_match(jd_dict: dict, resume_list: list) -> dict:

    # ── Education ──────────────────────────────────────────
    text = " ".join(resume_list)
    education_required = jd_dict.get("education_requirement", [])
    matched_education = [d for d in education_required if d in text]
    edu_score = (len(matched_education) / len(education_required) * 100) if education_required else 100

    # ── Skills ─────────────────────────────────────────────
    resume_text = text.lower()

    required  = jd_dict.get("required_skills", [])
    preferred = jd_dict.get("preferred_skills", [])

    matched_required  = []
    matched_preferred = []
    match_details     = {}   # skill → form that matched (for debugging/display)

    for skill in required:
        found, form = skill_present(skill, resume_text)
        if found:
            matched_required.append(skill)
            match_details[skill] = form

    for skill in preferred:
        found, form = skill_present(skill, resume_text)
        if found:
            matched_preferred.append(skill)
            match_details[skill] = form

    required_pct  = (len(matched_required)  / len(required))  * 100 if required  else 0
    preferred_pct = (len(matched_preferred) / len(preferred)) * 100 if preferred else 0

    # ── Weighted Final Score ────────────────────────────────
    # Required skills  → 60%
    # Preferred skills → 25%
    # Education        → 15%
    final_score = (required_pct * 0.60) + (preferred_pct * 0.25) + (edu_score * 0.15)

    return {
        "matched_required":   matched_required,
        "matched_preferred":  matched_preferred,
        "missing_required":   [s for s in required  if s not in matched_required],
        "missing_preferred":  [s for s in preferred if s not in matched_preferred],
        "matched_education":  matched_education,
        "match_details":      match_details,
        "required_pct":       round(required_pct,  2),
        "preferred_pct":      round(preferred_pct, 2),
        "Degree_Score":       round(edu_score,      2),
        "final_score":        round(final_score,    2),
    }