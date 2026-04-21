"""Job vs resume matching: TF-IDF, optional sentence embeddings, skill gap analysis."""

from __future__ import annotations

import re
from collections import Counter
from typing import Any, Optional

import numpy as np
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity

_embedding_model = None


def get_sentence_model():
    """Lazy-load sentence-transformers MiniLM for semantic similarity."""
    global _embedding_model
    if _embedding_model is None:
        from sentence_transformers import SentenceTransformer

        _embedding_model = SentenceTransformer("all-MiniLM-L6-v2")
    return _embedding_model


def tfidf_cosine_similarity(text_a: str, text_b: str) -> float:
    if not text_a.strip() or not text_b.strip():
        return 0.0
    vec = TfidfVectorizer(
        max_features=4096,
        ngram_range=(1, 2),
        stop_words="english",
        lowercase=True,
    )
    try:
        mat = vec.fit_transform([text_a, text_b])
        sim = cosine_similarity(mat[0:1], mat[1:2])[0][0]
        return float(max(0.0, min(1.0, sim)))
    except ValueError:
        return 0.0


def semantic_similarity(text_a: str, text_b: str) -> float:
    model = get_sentence_model()
    # Chunk long texts
    def chunks(s: str, size: int = 4000) -> list[str]:
        s = s.strip()
        if len(s) <= size:
            return [s]
        return [s[i : i + size] for i in range(0, len(s), size)]

    ca, cb = chunks(text_a), chunks(text_b)
    emb_a = model.encode(ca, convert_to_numpy=True, show_progress_bar=False)
    emb_b = model.encode(cb, convert_to_numpy=True, show_progress_bar=False)
    # Average pool then cosine
    va = np.mean(emb_a, axis=0)
    vb = np.mean(emb_b, axis=0)
    va = va / (np.linalg.norm(va) + 1e-9)
    vb = vb / (np.linalg.norm(vb) + 1e-9)
    return float(np.dot(va, vb))


def extract_jd_skills(job_text: str, resume_skills: list[str]) -> list[str]:
    """Infer skills mentioned in JD using same canonical list as nlp."""
    from app.nlp import CANONICAL_SKILLS, SKILL_ALIASES, clean_text

    text = clean_text(job_text).lower()
    found: dict[str, None] = {}
    for skill in CANONICAL_SKILLS:
        if skill.lower() in text:
            found[skill] = None
    for alias, canonical in SKILL_ALIASES.items():
        if re.search(rf"\b{re.escape(alias)}\b", text):
            found[canonical] = None
    # Include resume skills that appear in JD
    for s in resume_skills:
        if s.lower() in text:
            found[s] = None
    return list(found.keys())


# Extra noise to hide from "missing words" chips (ratio still uses full token set)
_LEXICAL_DISPLAY_NOISE = frozenset(
    {
        "need",
        "seek",
        "seeking",
        "looking",
        "must",
        "will",
        "with",
        "from",
        "this",
        "that",
        "your",
        "our",
        "role",
        "team",
        "work",
        "years",
        "year",
        "plus",
        "well",
        "able",
    }
)


def jd_resume_lexical_overlap(jd: str, resume: str) -> dict[str, Any]:
    """
    Share of meaningful JD words (4+ letters, not stopwords) that appear in the resume.
    Drives scoring when the JD does not mention our predefined tech glossary.
    """
    from sklearn.feature_extraction.text import ENGLISH_STOP_WORDS

    stop = ENGLISH_STOP_WORDS
    jd_tokens = set(re.findall(r"\b[a-z]{4,}\b", jd.lower()))
    res_tokens = set(re.findall(r"\b[a-z]{4,}\b", resume.lower()))
    jd_tokens = {w for w in jd_tokens if w not in stop}
    res_tokens = {w for w in res_tokens if w not in stop}
    if not jd_tokens:
        return {
            "ratio": 0.0,
            "matched_terms": [],
            "missing_terms": [],
            "jd_term_count": 0,
        }
    matched = sorted(jd_tokens & res_tokens)
    missing = sorted(jd_tokens - res_tokens)
    ratio = len(matched) / len(jd_tokens)
    return {
        "ratio": float(ratio),
        "matched_terms": matched[:60],
        "missing_terms": missing[:60],
        "jd_term_count": len(jd_tokens),
    }


def keyword_density(text: str, top_n: int = 25) -> list[dict[str, Any]]:
    """Token frequency (content words) for demo keyword density chart."""
    from sklearn.feature_extraction.text import ENGLISH_STOP_WORDS

    words = re.findall(r"\b[a-z]{3,}\b", text.lower())
    stop = ENGLISH_STOP_WORDS
    filtered = [w for w in words if w not in stop]
    ctr = Counter(filtered)
    total = sum(ctr.values()) or 1
    out = []
    for word, count in ctr.most_common(top_n):
        out.append(
            {
                "term": word,
                "count": count,
                "density": round(100.0 * count / total, 2),
            }
        )
    return out


def match_resume_to_job(
    resume_text: str,
    job_description: str,
    resume_skills: list[str],
    use_semantic: bool = True,
) -> dict[str, Any]:
    """
    Combined score (explicitly uses your pasted JD text):
    - Semantic similarity (sentence-transformers) on full resume vs full JD
    - TF–IDF cosine on full texts
    - Tech glossary: predefined skills mentioned in JD vs resume skills
    - JD vocabulary overlap: share of JD content words found in resume (critical when JD
      does not use our glossary terms)
    """
    rt = resume_text.strip()
    jd = job_description.strip()
    if not jd:
        raise ValueError("Job description is empty")

    if use_semantic:
        try:
            sem = semantic_similarity(rt, jd)
        except Exception:
            sem = tfidf_cosine_similarity(rt, jd)
    else:
        sem = tfidf_cosine_similarity(rt, jd)

    tfidf_full = tfidf_cosine_similarity(rt, jd)

    lex = jd_resume_lexical_overlap(jd, rt)
    ratio_lex = lex["ratio"]

    jd_skills = extract_jd_skills(jd, resume_skills)
    resume_set = {s.lower() for s in resume_skills}
    matched = [s for s in jd_skills if s.lower() in resume_set]
    missing = [s for s in jd_skills if s.lower() not in resume_set]

    if jd_skills:
        tech_cov = len(matched) / len(jd_skills)
        # Blend tech glossary match with plain-language JD word overlap
        alignment = 0.5 * tech_cov + 0.5 * ratio_lex
    else:
        tech_cov = None
        alignment = ratio_lex

    combined = 0.38 * sem + 0.28 * tfidf_full + 0.34 * alignment
    score_pct = round(100.0 * max(0.0, min(1.0, combined)), 1)

    jd_kw = keyword_density(jd, 15)
    missing_display = [
        t for t in (lex.get("missing_terms") or []) if t not in _LEXICAL_DISPLAY_NOISE
    ]

    recommendations = _build_recommendations(
        missing,
        jd_skills,
        jd_kw,
        missing_display,
    )

    tech_cov_pct = round(100.0 * tech_cov, 1) if tech_cov is not None else None

    return {
        "match_score": score_pct,
        "job_analyzed": {
            "char_count": len(jd),
            "preview": (jd[:280] + "…") if len(jd) > 280 else jd,
        },
        "components": {
            "semantic_or_primary": round(100 * sem, 1),
            "tfidf_overlap": round(100 * tfidf_full, 1),
            "tech_skill_coverage_pct": tech_cov_pct,
            "jd_vocabulary_overlap_pct": round(100 * ratio_lex, 1),
            "blended_alignment_pct": round(100 * alignment, 1),
        },
        "jd_skills_detected": jd_skills,
        "matched_skills": matched,
        "missing_skills": missing,
        "jd_terms_missing_from_resume": missing_display[:24],
        "jd_terms_matched_in_resume": (lex.get("matched_terms") or [])[:24],
        "recommendations": recommendations,
        "resume_keyword_density": keyword_density(rt, 20),
        "job_keyword_density": keyword_density(jd, 20),
    }


def _build_recommendations(
    missing: list[str],
    jd_skills: list[str],
    jd_kw: list[dict],
    missing_lexical: list[str],
) -> list[str]:
    recs: list[str] = []
    if missing:
        recs.append(
            "Add or emphasize these skills from the job posting: "
            + ", ".join(missing[:12])
            + ("..." if len(missing) > 12 else "")
        )
    if missing_lexical and len(missing_lexical) > 0:
        recs.append(
            "Your resume is light on these words from the job description: "
            + ", ".join(missing_lexical[:14])
            + ("..." if len(missing_lexical) > 14 else "")
        )
    if jd_skills:
        recs.append(
            f"Align your summary and experience bullets with {len(jd_skills)} key technologies listed in the role."
        )
    top_terms = [k["term"] for k in jd_kw[:8]]
    if top_terms:
        recs.append(
            "Mirror important JD phrases naturally in your resume: "
            + ", ".join(top_terms)
        )
    if not recs:
        recs.append("Tailor your headline and summary to reflect the role's core requirements.")
    return recs
