"""Text cleaning, NER, and skill extraction with spaCy + keyword normalization."""

from __future__ import annotations

import re
from typing import Optional

# Tech / professional skill aliases → canonical form (lowercase keys)
SKILL_ALIASES: dict[str, str] = {
    "js": "JavaScript",
    "javascript": "JavaScript",
    "ts": "TypeScript",
    "typescript": "TypeScript",
    "node": "Node.js",
    "nodejs": "Node.js",
    "node.js": "Node.js",
    "react.js": "React",
    "reactjs": "React",
    "react": "React",
    "vue": "Vue.js",
    "vuejs": "Vue.js",
    "angular": "Angular",
    "py": "Python",
    "python3": "Python",
    "python": "Python",
    "django": "Django",
    "flask": "Flask",
    "fastapi": "FastAPI",
    "java": "Java",
    "spring": "Spring Boot",
    "spring boot": "Spring Boot",
    "c#": "C#",
    "csharp": "C#",
    ".net": ".NET",
    "dotnet": ".NET",
    "go": "Go",
    "golang": "Go",
    "rust": "Rust",
    "cpp": "C++",
    "c++": "C++",
    "sql": "SQL",
    "postgres": "PostgreSQL",
    "postgresql": "PostgreSQL",
    "mysql": "MySQL",
    "mongodb": "MongoDB",
    "mongo": "MongoDB",
    "redis": "Redis",
    "aws": "AWS",
    "azure": "Azure",
    "gcp": "GCP",
    "google cloud": "GCP",
    "docker": "Docker",
    "kubernetes": "Kubernetes",
    "k8s": "Kubernetes",
    "terraform": "Terraform",
    "git": "Git",
    "github": "GitHub",
    "gitlab": "GitLab",
    "ci/cd": "CI/CD",
    "jenkins": "Jenkins",
    "graphql": "GraphQL",
    "rest": "REST API",
    "restful": "REST API",
    "nlp": "NLP",
    "machine learning": "Machine Learning",
    "ml": "Machine Learning",
    "deep learning": "Deep Learning",
    "dl": "Deep Learning",
    "tensorflow": "TensorFlow",
    "pytorch": "PyTorch",
    "pandas": "Pandas",
    "numpy": "NumPy",
    "scikit-learn": "scikit-learn",
    "sklearn": "scikit-learn",
    "spark": "Apache Spark",
    "kafka": "Kafka",
    "elasticsearch": "Elasticsearch",
    "linux": "Linux",
    "agile": "Agile",
    "scrum": "Scrum",
    "html": "HTML",
    "html5": "HTML",
    "css": "CSS",
    "css3": "CSS",
    "tailwind": "Tailwind CSS",
    "tailwindcss": "Tailwind CSS",
    "sass": "Sass",
    "scss": "Sass",
    "webpack": "Webpack",
    "vite": "Vite",
    "redux": "Redux",
    "next.js": "Next.js",
    "nextjs": "Next.js",
    "express": "Express.js",
    "express.js": "Express.js",
}

# Canonical skills to scan for in text (order: longer phrases first for greedy match)
CANONICAL_SKILLS: list[str] = sorted(
    set(SKILL_ALIASES.values()),
    key=len,
    reverse=True,
)

_EMAIL_RE = re.compile(
    r"\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Z|a-z]{2,}\b",
    re.I,
)
_PHONE_RE = re.compile(
    r"(?:\+?\d{1,3}[-.\s]?)?(?:\(?\d{3}\)?[-.\s]?)?\d{3}[-.\s]?\d{4}\b"
    r"|\+\d{10,15}\b",
)

_nlp = None


def get_spacy_nlp():
    global _nlp
    if _nlp is None:
        import spacy

        try:
            _nlp = spacy.load("en_core_web_sm")
        except OSError:
            raise RuntimeError(
                "spaCy model en_core_web_sm not found. Run: python -m spacy download en_core_web_sm"
            )
    return _nlp


def clean_text(raw: str) -> str:
    """Remove noise and normalize for NLP."""
    t = raw.replace("\x00", " ")
    t = re.sub(r"https?://\S+", " ", t)
    t = re.sub(r"[^\S\n]+", " ", t)
    t = re.sub(r"\n{3,}", "\n\n", t)
    return t.strip()


def extract_email(text: str) -> Optional[str]:
    m = _EMAIL_RE.search(text)
    return m.group(0) if m else None


def extract_phone(text: str) -> Optional[str]:
    for m in _PHONE_RE.finditer(text):
        digits = re.sub(r"\D", "", m.group(0))
        if 10 <= len(digits) <= 15:
            return m.group(0).strip()
    return None


_NAME_LINE_RE = re.compile(r"^[A-Za-z][A-Za-z\s'.-]{1,80}$")


def extract_name_spacy(text: str) -> Optional[str]:
    lines = [ln.strip() for ln in text.split("\n") if ln.strip()]
    # Resumes usually start with the candidate name (2–5 tokens, letters only)
    for line in lines[:4]:
        parts = line.split()
        if 2 <= len(parts) <= 5 and _NAME_LINE_RE.match(line) and "@" not in line:
            if not any(p.lower() in ("summary", "experience", "skills", "education") for p in parts):
                return line
    nlp = get_spacy_nlp()
    doc = nlp(text[:5000])
    for ent in doc.ents:
        if ent.label_ == "PERSON" and 2 <= len(ent.text.split()) <= 4:
            return ent.text.strip()
    return None


def extract_education_sections(text: str) -> list[str]:
    """Lines following Education / Academic headers, plus degree-like lines."""
    lines = [ln.strip() for ln in text.split("\n") if ln.strip()]
    header_re = re.compile(
        r"^(education|academic|qualifications?|university)\b",
        re.I,
    )
    out: list[str] = []
    capture = False
    for i, line in enumerate(lines):
        if header_re.match(line) and len(line) < 100:
            capture = True
            continue
        if capture:
            if re.match(
                r"^(experience|employment|skills|projects|certifications?)\b",
                line,
                re.I,
            ):
                break
            if len(line) > 5:
                out.append(line)
            if len(out) >= 8:
                break
    if not out:
        for line in lines:
            low = line.lower()
            if any(
                x in low
                for x in (
                    "bachelor",
                    "master",
                    "ph.d",
                    "phd",
                    "b.s.",
                    "m.s.",
                    "b.tech",
                    "m.tech",
                    "university",
                    "college",
                    "institute",
                )
            ) and len(line) < 200:
                out.append(line)
    return (out[:10] if out else _fallback_education_spacy(text))[:10]


def _fallback_education_spacy(text: str) -> list[str]:
    nlp = get_spacy_nlp()
    doc = nlp(text[:8000])
    out: list[str] = []
    for ent in doc.ents:
        if ent.label_ == "ORG" and len(ent.text) > 5:
            out.append(ent.text.strip())
    return list(dict.fromkeys(out))[:6]


def extract_experience_sections(text: str) -> list[str]:
    """Heuristic bullets and experience blocks."""
    exp_keywords = (
        "experience",
        "employment",
        "work history",
        "professional experience",
        "career",
    )
    lines = text.split("\n")
    bullets: list[str] = []
    capture = False
    for line in lines:
        l = line.strip()
        low = l.lower()
        if any(k in low for k in exp_keywords) and len(l) < 100:
            capture = True
            continue
        if capture and (l.startswith("•") or l.startswith("-") or re.match(r"^\d{4}", l)):
            bullets.append(re.sub(r"^[•\-\*]\s*", "", l))
        elif capture and len(l) > 40 and (" at " in low or " - " in l):
            bullets.append(l)
    if not bullets:
        # date-range lines
        for line in lines:
            if re.search(r"20\d{2}\s*[-–]\s*(20\d{2}|present|current)", line, re.I):
                bullets.append(line.strip())
    return bullets[:15]


def normalize_skill_token(token: str) -> Optional[str]:
    t = token.strip().lower()
    if t in SKILL_ALIASES:
        return SKILL_ALIASES[t]
    return None


def extract_skills(text: str) -> list[str]:
    """Match predefined canonical skills and aliases in cleaned text."""
    clean = clean_text(text)
    lower = clean.lower()
    found: dict[str, None] = {}

    # Longest-first phrase match for canonical skills
    for skill in CANONICAL_SKILLS:
        sk_lower = skill.lower()
        if sk_lower in lower:
            found[skill] = None
            continue
        # word boundary-ish for short tokens
        if len(skill) <= 3:
            if re.search(rf"\b{re.escape(skill)}\b", clean, re.I):
                found[skill] = None

    # Alias scan
    for alias, canonical in SKILL_ALIASES.items():
        if re.search(rf"\b{re.escape(alias)}\b", lower):
            found[canonical] = None

    return list(found.keys())


def enrich_skills_with_ner(text: str, skills: list[str]) -> list[str]:
    """Optional: ORG/product entities that look like technologies."""
    nlp = get_spacy_nlp()
    doc = nlp(text[:10000])
    extra: set[str] = set(skills)
    tech_like = {"ORG", "PRODUCT", "WORK_OF_ART"}
    for ent in doc.ents:
        if ent.label_ in tech_like and 2 <= len(ent.text) <= 30:
            t = ent.text.strip()
            if t[0].isupper() and t not in extra:
                norm = normalize_skill_token(t)
                if norm:
                    extra.add(norm)
    return sorted(extra, key=str.lower)


def parse_resume_structured(raw_text: str) -> dict:
    """Full structured extraction pipeline."""
    text = clean_text(raw_text)
    skills = extract_skills(text)
    skills = enrich_skills_with_ner(text, skills)

    return {
        "name": extract_name_spacy(text),
        "email": extract_email(text),
        "phone": extract_phone(text),
        "skills": skills,
        "education": extract_education_sections(text),
        "experience": extract_experience_sections(text),
        "cleaned_text_preview": text[:2000],
    }
