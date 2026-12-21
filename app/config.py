import os


class Settings:
    database_url: str = os.getenv("DATABASE_URL", "sqlite:///./data.db")
    redis_url: str = os.getenv("REDIS_URL", "")  # empty = cache disabled
    llm_enabled: bool = os.getenv("LLM_ENABLED", "false").lower() == "true"
    llm_base_url: str = os.getenv("LLM_BASE_URL", "https://api.openai.com/v1")
    llm_api_key: str = os.getenv("LLM_API_KEY", "")
    llm_model: str = os.getenv("LLM_MODEL", "gpt-4o-mini")
    max_text_chars: int = int(os.getenv("MAX_TEXT_CHARS", "50000"))


settings = Settings()
