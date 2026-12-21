# AI Resume Matcher

[![CI](https://github.com/shahza-najeeb/ai-resume-matcher/actions/workflows/ci.yml/badge.svg)](https://github.com/shahza-najeeb/ai-resume-matcher/actions/workflows/ci.yml)

Explainable resume ↔ job-description matching API. Paste or upload a resume plus a job description and get a match score, matched/missing skills, keyword gaps, and honest suggestions.

**Runs with zero setup and no API key.** An LLM summary is optional and off by default.

## How the "AI" works (and its limits)

| Layer | Technique | Why |
|---|---|---|
| Skill extraction | Curated taxonomy (~50 skills) with aliases + boundary-aware regex | Deterministic: a skill is reported only if it literally appears. No hallucinated skills. |
| Text similarity | TF-IDF (1–2 grams, English stop-words) + cosine similarity via scikit-learn | Classic, fast, explainable baseline for document similarity. |
| Score | `100 × (0.6 × skill coverage + 0.4 × text similarity)` | Transparent formula, documented here — not a black box. |
| LLM summary (optional) | Any OpenAI-compatible chat API, behind `LLM_ENABLED` | Natural-language summary only; never changes the score. |

**Limitations, honestly:** keyword matching cannot judge depth of experience, seniority, or soft skills; the taxonomy only knows listed skills (extend `app/skills.py`); TF-IDF rewards shared vocabulary, so wording matters. The score is a tailoring aid, **not** a hiring prediction, and no accuracy claim is made. Never add skills you don't have — use the missing list as a learning plan.

## Architecture

```mermaid
flowchart LR
  Client -->|POST /api/match| API[FastAPI]
  API --> Skills[Skill extraction]
  API --> TFIDF[TF-IDF similarity]
  API -.optional.-> Redis[(Redis cache)]
  API -.optional.-> LLM[LLM summary]
  API --> DB[(PostgreSQL / SQLite<br/>scores only, no resume text)]
```

Privacy by design: only score + matched/missing skill names are persisted — never raw resume text.

## Run

```bash
# Local (SQLite, no Docker needed)
pip install -r requirements.txt
uvicorn app.main:app --reload
# → http://localhost:8000/docs

# Or full stack (API + PostgreSQL + Redis)
docker compose up --build
```

## API examples

```bash
curl -X POST localhost:8000/api/match -H 'Content-Type: application/json' -d '{
  "resume_text": "Backend developer: Python, Django, PostgreSQL, Redis, Docker, REST APIs, Git.",
  "job_description": "We need Python, Django REST Framework, PostgreSQL, Kubernetes, AWS and CI/CD."
}'

# Upload a resume file instead (.txt or .pdf)
curl -X POST localhost:8000/api/match/file \
  -F resume_file=@samples/resume.txt \
  -F job_description="$(cat samples/job-description.txt)"
```

Response:

```json
{
  "score": 38.3, "skill_coverage": 0.5, "text_similarity": 0.207,
  "matched_skills": ["Python", "Django", "PostgreSQL", "REST APIs"],
  "missing_skills": ["Django REST Framework", "Kubernetes", "AWS", "CI/CD"],
  "extra_skills": ["Redis", "Docker", "Git", "JWT", "pytest", "Celery"],
  "keyword_gaps": ["kubernetes", "aws"],
  "suggestions": ["..."], "analysis_id": 1, "llm_summary": null
}
```

| Endpoint | Description |
|---|---|
| `POST /api/match` | Match resume text + JD text |
| `POST /api/match/file` | Match uploaded `.txt`/`.pdf` resume + JD |
| `GET /api/skills` | Supported skill taxonomy |
| `GET /health` | Health check |

## Configuration

See `.env.example`. Defaults: SQLite, cache off, LLM off. Set `DATABASE_URL` for PostgreSQL, `REDIS_URL` for caching, `LLM_ENABLED=true` + `LLM_API_KEY` for summaries (any OpenAI-compatible endpoint via `LLM_BASE_URL`).

## Tests

```bash
pip install -r requirements-dev.txt
pytest -q
```

## Roadmap

- Embedding-based semantic similarity as an optional scorer, compared against TF-IDF
- Larger, data-driven skill taxonomy
- Simple web UI
