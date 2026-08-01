import re
from typing import Any, Optional

SKILL_KEYWORDS = {
    "python", "java", "javascript", "typescript", "html", "css", "react",
    "angular", "vue", "node.js", "nodejs", "flask", "django", "fastapi", "sql",
    "mysql", "postgresql", "mongodb", "docker", "kubernetes", "aws", "azure",
    "git", "github", "linux", "machine learning", "deep learning", "nlp",
    "spacy", "scikit-learn", "tensorflow", "pytorch", "pandas", "numpy",
    "data analysis", "excel", "power bi", "agile", "scrum", "rest api",
    "c++", "c#", "spring", "php", "go", "rust", "android", "ios", "jenkins",
    "ci/cd", "microservices", "communication", "leadership", "project management",
}

EMAIL_PATTERN = re.compile(r"[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}")
PHONE_PATTERN = re.compile(
    r"(?:\+?\d{1,3}[-.\s]?)?(?:\(?\d{2,4}\)?[-.\s]?)?\d{3,4}[-.\s]?\d{4}"
)

_nlp = None


def get_nlp():
    global _nlp
    if _nlp is None:
        try:
            import spacy
            try:
                _nlp = spacy.load("en_core_web_sm")
            except OSError:
                from spacy.cli import download
                download("en_core_web_sm")
                _nlp = spacy.load("en_core_web_sm")
        except Exception:
            _nlp = False
    return _nlp


def extract_email(text: str) -> Optional[str]:
    match = EMAIL_PATTERN.search(text)
    return match.group(0) if match else None


def extract_phone(text: str) -> Optional[str]:
    for match in PHONE_PATTERN.finditer(text):
        candidate = match.group(0).strip()
        digits = re.sub(r"\D", "", candidate)
        if 10 <= len(digits) <= 15:
            return candidate
    return None


def extract_name(doc) -> Optional[str]:
    for ent in doc.ents:
        if ent.label_ == "PERSON" and len(ent.text.split()) >= 2:
            return ent.text.strip()
    lines = [line.strip() for line in doc.text.splitlines() if line.strip()]
    if lines:
        first = lines[0]
        if len(first.split()) <= 4 and not EMAIL_PATTERN.search(first):
            return first
    return None


def extract_skills(text: str) -> list:
    lower = text.lower()
    found = []
    for skill in sorted(SKILL_KEYWORDS, key=len, reverse=True):
        if skill in lower and skill.title() not in found:
            found.append(skill.title() if skill.islower() else skill)
    return found[:25]


def extract_education(text: str) -> list:
    keywords = ("bachelor", "master", "phd", "b.tech", "mba", "university", "college", "degree")
    entries = []
    for line in text.splitlines():
        clean = line.strip()
        if len(clean) >= 10 and any(kw in clean.lower() for kw in keywords):
            entries.append(clean[:200])
    return entries[:5]


def extract_experience(text: str) -> list:
    entries = []
    in_section = False
    for line in text.splitlines():
        clean = line.strip()
        if not clean:
            continue
        lower = clean.lower()
        if any(kw in lower for kw in ("experience", "work history", "employment")):
            in_section = True
            continue
        if in_section and any(kw in lower for kw in ("education", "skills", "projects")):
            break
        if in_section and len(clean) > 15:
            entries.append(clean[:250])
    return entries[:8]


def parse_resume(text: str) -> dict[str, Any]:
    nlp = get_nlp()
    name = None
    if nlp:
        doc = nlp(text[:100000])
        name = extract_name(doc)
    if not name:
        lines = [line.strip() for line in text.splitlines() if line.strip()]
        if lines and len(lines[0].split()) <= 4 and not EMAIL_PATTERN.search(lines[0]):
            name = lines[0]
    return {
        "name": name,
        "email": extract_email(text),
        "phone": extract_phone(text),
        "skills": extract_skills(text),
        "education": extract_education(text),
        "experience": extract_experience(text),
    }
