"""Optional LLM summary via any OpenAI-compatible API. Disabled by default;
the matcher works fully without it and no API key is needed to run."""
import httpx

from app.config import settings


async def summarise(result: dict) -> str | None:
    if not (settings.llm_enabled and settings.llm_api_key):
        return None
    prompt = ("In 3 short sentences, summarise this resume/job match for the candidate. "
              f"Score {result['score']}/100. Matched: {', '.join(result['matched_skills']) or 'none'}. "
              f"Missing: {', '.join(result['missing_skills']) or 'none'}. "
              "Be honest; do not invent experience.")
    try:
        async with httpx.AsyncClient(timeout=20) as client:
            r = await client.post(f"{settings.llm_base_url}/chat/completions",
                                  headers={"Authorization": f"Bearer {settings.llm_api_key}"},
                                  json={"model": settings.llm_model,
                                        "messages": [{"role": "user", "content": prompt}]})
            r.raise_for_status()
            return r.json()["choices"][0]["message"]["content"].strip()
    except Exception:
        return None  # LLM is an enhancement, never a dependency
