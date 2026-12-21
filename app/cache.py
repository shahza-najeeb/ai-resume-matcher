"""Optional Redis cache keyed by content hash. No-op when REDIS_URL is unset."""
import hashlib
import json

from app.config import settings

_client = None
if settings.redis_url:
    try:
        import redis
        _client = redis.Redis.from_url(settings.redis_url, decode_responses=True, socket_timeout=2)
    except Exception:
        _client = None


def _key(resume: str, jd: str) -> str:
    return "match:" + hashlib.sha256((resume + "\x00" + jd).encode()).hexdigest()


def get(resume: str, jd: str) -> dict | None:
    if not _client:
        return None
    try:
        raw = _client.get(_key(resume, jd))
        return json.loads(raw) if raw else None
    except Exception:
        return None


def put(resume: str, jd: str, result: dict) -> None:
    if _client:
        try:
            _client.setex(_key(resume, jd), 3600, json.dumps(result))
        except Exception:
            pass
