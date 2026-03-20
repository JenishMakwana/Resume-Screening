from rapidfuzz import fuzz
import re

# ── Semantic Matching Setup (Optional) ─────────────────────────
try:
    from transformers import AutoTokenizer, AutoModel
    import torch
    import torch.nn.functional as F

    TOKENIZER = AutoTokenizer.from_pretrained("sentence-transformers/all-MiniLM-L6-v2")
    MODEL = AutoModel.from_pretrained("sentence-transformers/all-MiniLM-L6-v2")
    SEMANTIC_ENABLED = True

    def mean_pooling(model_output, attention_mask):
        token_embeddings = model_output[0]
        input_mask_expanded = attention_mask.unsqueeze(-1).expand(token_embeddings.size()).float()
        return torch.sum(token_embeddings * input_mask_expanded, 1) / torch.clamp(input_mask_expanded.sum(1), min=1e-9)

    def get_embeddings(texts: list[str]):
        encoded_input = TOKENIZER(texts, padding=True, truncation=True, return_tensors='pt')
        with torch.no_grad():
            model_output = MODEL(**encoded_input)
        embeddings = mean_pooling(model_output, encoded_input['attention_mask'])
        return F.normalize(embeddings, p=2, dim=1)

except ImportError:
    SEMANTIC_ENABLED = False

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
    """
    skill_lower = skill.lower().strip()
    forms = {skill_lower}

    # If it maps to a canonical, get all aliases of that canonical
    canonical = ALIAS_TO_CANONICAL.get(skill_lower)
    if canonical:
        forms.add(canonical)
        forms.update(a.lower().strip() for a in SKILL_ALIASES.get(canonical, []))

    return list(forms)


def chunk_text(text: str, chunk_size: int = 50, overlap: int = 10) -> list[str]:
    """
    Splits text into overlapping chunks of words.
    """
    words = text.split()
    if len(words) <= chunk_size:
        return [text]
    
    chunks = []
    for i in range(0, len(words), chunk_size - overlap):
        chunk = " ".join(words[i : i + chunk_size])
        chunks.append(chunk)
        if i + chunk_size >= len(words):
            break
    return chunks


class SemanticCache:
    """
    Caches embeddings for resume chunks to avoid redundant computations.
    """
    def __init__(self):
        self.resume_hash = None
        self.chunk_embeddings = None

    def get_embeddings(self, text: str):
        current_hash = hash(text)
        if self.resume_hash != current_hash:
            self.resume_hash = current_hash
            chunks = chunk_text(text)
            if SEMANTIC_ENABLED:
                self.chunk_embeddings = get_embeddings(chunks)
            else:
                self.chunk_embeddings = None
        return self.chunk_embeddings

_CACHE = SemanticCache()


def skill_present(skill: str, resume_text: str) -> tuple[bool, str, str]:
    """
    Returns (matched: bool, matched_form: str, method: str)
    Fallback chain: alias -> regex -> fuzzy -> semantic
    """
    all_forms = normalize_skill(skill)
    skill_lower = skill.lower().strip()

    # 1. Alias lookup (via normalize_skill results)
    # This is implicit in the other steps, but let's prioritize exact matches 
    # of the skill or its aliases.

    for form in all_forms:
        # 2. Word / phrase boundary match (Regex)
        pattern = r'\b' + re.escape(form) + r'\b'
        if re.search(pattern, resume_text):
            method = "alias" if form != skill_lower else "regex"
            return True, form, method

        # 3. Fuzzy match
        words_in_form = len(form.split())
        threshold = 92 if words_in_form == 1 else 88
        if fuzz.partial_ratio(form, resume_text) > threshold:
            return True, form, "fuzzy"

    # 4. Semantic Similarity (Last fallback)
    if SEMANTIC_ENABLED:
        chunk_embeddings = _CACHE.get_embeddings(resume_text)
        if chunk_embeddings is not None:
            skill_embedding = get_embeddings([skill_lower])
            # cosine similarity for normalized embeddings is dot product
            cosine_scores = torch.mm(skill_embedding, chunk_embeddings.transpose(0, 1))
            max_score = torch.max(cosine_scores).item()
            if max_score > 0.75:
                return True, skill_lower, "semantic"

    return False, "", ""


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
    match_details     = {}   # skill → form that matched
    match_method      = {}   # skill → method used

    for skill in required:
        found, form, method = skill_present(skill, resume_text)
        if found:
            matched_required.append(skill)
            match_details[skill] = form
            match_method[skill] = method

    for skill in preferred:
        found, form, method = skill_present(skill, resume_text)
        if found:
            matched_preferred.append(skill)
            match_details[skill] = form
            match_method[skill] = method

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
        "match_method":       match_method,
        "required_pct":       round(required_pct,  2),
        "preferred_pct":      round(preferred_pct, 2),
        "Degree_Score":       round(edu_score,      2),
        "final_score":        round(final_score,    2),
    }