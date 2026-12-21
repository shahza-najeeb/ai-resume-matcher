from app.matcher import analyse, tfidf_similarity
from app.skills import extract_skills

RESUME = "Backend developer: Python, Django, PostgreSQL, Redis, Docker, REST APIs, Git, pytest."
JD = "We need Python, Django REST Framework, PostgreSQL, Kubernetes, AWS and CI/CD experience."


def test_extract_skills_aliases_and_boundaries():
    assert extract_skills("Built with NestJS, postgres and k8s") == ["NestJS", "PostgreSQL", "Kubernetes"]
    assert "Java" not in extract_skills("JavaScript developer")  # no substring false positive
    assert extract_skills("") == []


def test_tfidf_similarity_bounds():
    assert tfidf_similarity("python django postgres", "python django postgres") > 0.99
    assert tfidf_similarity("", "python") == 0.0
    assert 0 <= tfidf_similarity(RESUME, JD) <= 1


def test_analyse_gap_report():
    r = analyse(RESUME, JD)
    assert set(r["matched_skills"]) == {"Python", "Django", "PostgreSQL"}
    assert "Kubernetes" in r["missing_skills"] and "AWS" in r["missing_skills"]
    assert "Redis" in r["extra_skills"]
    assert 0 < r["score"] < 100 and r["suggestions"]


def test_analyse_no_jd_skills():
    r = analyse(RESUME, "A friendly workplace with great culture and free snacks daily.")
    assert r["skill_coverage"] == 0.0 and r["matched_skills"] == []
