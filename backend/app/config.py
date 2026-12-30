import os
from functools import lru_cache
from pydantic import SecretStr, model_validator
from pydantic_settings import BaseSettings

class Settings(BaseSettings):
    environment: str = "development"
    admin_key: SecretStr = SecretStr("")
    allowed_origins: str = "http://localhost:5173"
    database_url: SecretStr = SecretStr("")
    db_ssl: str = "require"
    trusted_proxy_hops: int | None = None  # unset: 1 in production, 0 locally
    llm_daily_cap: int = 70  # fits Groq's free daily tokens
    ai_review: bool = False  # a second AI call that checks each draft; costs free quota
    redis_url: SecretStr = SecretStr("")
    turnstile_secret_key: SecretStr = SecretStr("")
    groq_api_key: SecretStr = SecretStr("")
    groq_model: str = "openai/gpt-oss-120b"
    groq_fallback_model: str = "openai/gpt-oss-20b"  # empty turns fallback off
    youtube_api_key: SecretStr = SecretStr("")
    tavily_api_key: SecretStr = SecretStr("")

    @property
    def is_production(self) -> bool:
        return self.environment == "production" or "K_SERVICE" in os.environ

    @model_validator(mode="after")
    def require_strong_key(self):
        if self.is_production and len(self.admin_key.get_secret_value()) < 16:
            raise ValueError("ADMIN_KEY of 16+ characters is required in production")
        if self.is_production and not self.database_url.get_secret_value():
            raise ValueError("DATABASE_URL is required in production")
        if self.is_production and not (self.redis_url.get_secret_value() and self.turnstile_secret_key.get_secret_value()):
            raise ValueError("REDIS_URL and TURNSTILE_SECRET_KEY are required in production")
        return self

@lru_cache
def get_settings() -> Settings:
    return Settings()
