import os

os.environ["DATABASE_URL"] = "sqlite:///./test.db"

from fastapi.testclient import TestClient  # noqa: E402

from app.main import app  # noqa: E402

client = TestClient(app)
PAYLOAD = {
    "resume_text": "Java developer with Spring Boot, PostgreSQL, Kafka, Docker and JUnit testing experience.",
    "job_description": "Backend role requiring Java, Spring Boot, PostgreSQL, Kubernetes and AWS.",
}


def test_health_and_skills():
    assert client.get("/health").json()["status"] == "ok"
    assert client.get("/api/skills").json()["count"] > 40


def test_match_endpoint():
    r = client.post("/api/match", json=PAYLOAD)
    assert r.status_code == 200
    body = r.json()
    assert "Spring Boot" in body["matched_skills"]
    assert "Kubernetes" in body["missing_skills"]
    assert body["llm_summary"] is None  # disabled by default, no key needed


def test_match_validation():
    assert client.post("/api/match", json={"resume_text": "short", "job_description": "short"}).status_code == 422


def test_match_file_txt():
    r = client.post("/api/match/file",
                    files={"resume_file": ("resume.txt", PAYLOAD["resume_text"].encode(), "text/plain")},
                    data={"job_description": PAYLOAD["job_description"]})
    assert r.status_code == 200 and r.json()["score"] > 0


def test_match_file_rejects_bad_type():
    r = client.post("/api/match/file",
                    files={"resume_file": ("resume.docx", b"x" * 100, "application/octet-stream")},
                    data={"job_description": PAYLOAD["job_description"]})
    assert r.status_code == 415
