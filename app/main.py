"""AI Resume–Job Description Matcher API.

POST /api/match        JSON {resume_text, job_description}
POST /api/match/file   multipart resume file (.txt/.pdf) + job_description field
GET  /api/skills       supported skill taxonomy
GET  /health
"""
import io

from fastapi import FastAPI, File, Form, HTTPException, UploadFile
from pydantic import BaseModel, Field

from app import cache, db, llm
from app.config import settings
from app.matcher import analyse
from app.skills import SKILLS

from contextlib import asynccontextmanager


@asynccontextmanager
async def lifespan(_app: FastAPI):
    db.init_db()
    yield


app = FastAPI(title="AI Resume Matcher", version="1.0.0", lifespan=lifespan,
              description="Explainable resume/JD matching: skill extraction + TF-IDF similarity.")


class MatchRequest(BaseModel):
    resume_text: str = Field(min_length=20, max_length=settings.max_text_chars)
    job_description: str = Field(min_length=20, max_length=settings.max_text_chars)


async def _run(resume: str, jd: str, source: str) -> dict:
    result = cache.get(resume, jd)
    if result is None:
        result = analyse(resume, jd)
        cache.put(resume, jd, result)
    result = {**result, "analysis_id": db.save_analysis(result, source),
              "llm_summary": await llm.summarise(result)}
    return result


@app.get("/health")
def health() -> dict:
    return {"status": "ok", "llm_enabled": settings.llm_enabled}


@app.get("/api/skills")
def skills() -> dict:
    return {"skills": sorted(SKILLS), "count": len(SKILLS)}


@app.post("/api/match")
async def match(req: MatchRequest) -> dict:
    return await _run(req.resume_text, req.job_description, "text")


@app.post("/api/match/file")
async def match_file(resume_file: UploadFile = File(...),
                     job_description: str = Form(..., min_length=20)) -> dict:
    raw = await resume_file.read()
    if len(raw) > 2_000_000:
        raise HTTPException(413, "Resume file too large (max 2 MB)")
    name = (resume_file.filename or "").lower()
    if name.endswith(".pdf"):
        try:
            from pypdf import PdfReader
            text = "\n".join(p.extract_text() or "" for p in PdfReader(io.BytesIO(raw)).pages)
        except Exception:
            raise HTTPException(422, "Could not extract text from PDF")
    elif name.endswith(".txt"):
        text = raw.decode("utf-8", errors="ignore")
    else:
        raise HTTPException(415, "Only .txt and .pdf resumes are supported")
    if len(text.strip()) < 20:
        raise HTTPException(422, "Resume text too short or empty")
    return await _run(text[: settings.max_text_chars], job_description, "file")
