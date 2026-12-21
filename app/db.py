"""Optional persistence of analysis results (scores/skills only, never raw resume text)."""
import json
from datetime import datetime, timezone

from sqlalchemy import DateTime, Float, Integer, String, Text, create_engine
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column, sessionmaker

from app.config import settings

connect_args = {"check_same_thread": False} if settings.database_url.startswith("sqlite") else {}
engine = create_engine(settings.database_url, connect_args=connect_args)
Session = sessionmaker(bind=engine)


class Base(DeclarativeBase):
    pass


class Analysis(Base):
    __tablename__ = "analyses"
    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=lambda: datetime.now(timezone.utc))
    score: Mapped[float] = mapped_column(Float)
    matched_skills: Mapped[str] = mapped_column(Text, default="[]")
    missing_skills: Mapped[str] = mapped_column(Text, default="[]")
    source: Mapped[str] = mapped_column(String(20), default="text")


def init_db() -> None:
    Base.metadata.create_all(engine)


def save_analysis(result: dict, source: str) -> int | None:
    try:
        with Session() as s:
            row = Analysis(score=result["score"], source=source,
                           matched_skills=json.dumps(result["matched_skills"]),
                           missing_skills=json.dumps(result["missing_skills"]))
            s.add(row); s.commit(); s.refresh(row)
            return row.id
    except Exception:
        return None  # persistence must never break matching
