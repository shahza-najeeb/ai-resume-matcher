"""Core matching: TF-IDF cosine similarity + skill gap analysis."""
import re
from collections import Counter

from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity

from app.skills import extract_skills

STOP = set("the and for with you will are our this that from have has your work team years year experience using use used ability strong good".split())


def tfidf_similarity(a: str, b: str) -> float:
    """Cosine similarity of TF-IDF vectors, 0..1. 0 if either text is empty."""
    if not a.strip() or not b.strip():
        return 0.0
    try:
        matrix = TfidfVectorizer(stop_words="english", ngram_range=(1, 2)).fit_transform([a, b])
    except ValueError:  # vocabulary empty after stop-word removal
        return 0.0
    return float(cosine_similarity(matrix[0], matrix[1])[0][0])


def top_keywords(text: str, n: int = 15) -> list[str]:
    words = [w.strip(".") for w in re.findall(r"[a-z][a-z+#.]{2,}", text.lower())]
    words = [w for w in words if w not in STOP and len(w) > 2]
    return [w for w, _ in Counter(words).most_common(n)]


def analyse(resume: str, job_description: str) -> dict:
    resume_skills, jd_skills = extract_skills(resume), extract_skills(job_description)
    matched = [s for s in jd_skills if s in resume_skills]
    missing = [s for s in jd_skills if s not in resume_skills]
    extra = [s for s in resume_skills if s not in jd_skills]
    coverage = len(matched) / len(jd_skills) if jd_skills else 0.0
    similarity = tfidf_similarity(resume, job_description)
    # Transparent blend, documented in README — not a hiring prediction.
    score = round(100 * (0.6 * coverage + 0.4 * similarity), 1)
    jd_keywords = top_keywords(job_description)
    resume_lower = resume.lower()
    return {
        "score": score,
        "skill_coverage": round(coverage, 3),
        "text_similarity": round(similarity, 3),
        "matched_skills": matched,
        "missing_skills": missing,
        "extra_skills": extra,
        "keyword_gaps": [k for k in jd_keywords if k not in resume_lower],
        "suggestions": _suggestions(missing, coverage),
    }


def _suggestions(missing: list[str], coverage: float) -> list[str]:
    tips = []
    if missing:
        tips.append(f"If you genuinely have experience with {', '.join(missing[:5])}, name it explicitly in your resume — keyword filters cannot infer it.")
    if coverage < 0.5:
        tips.append("Skill coverage is below 50%: check whether this role is a realistic fit before applying.")
    elif coverage >= 0.8:
        tips.append("Strong skill coverage: mirror the job description's exact wording for your matched skills.")
    tips.append("Never add skills you do not have; use missing skills as a learning list instead.")
    return tips
