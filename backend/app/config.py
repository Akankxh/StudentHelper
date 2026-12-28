import os
from functools import lru_cache
from pydantic import SecretStr, model_validator
from pydantic_settings import BaseSettings

class Settings(BaseSettings):
    environment: str = "development"
    admin_key: SecretStr = SecretStr("")
    allowed_origins: str = "http://localhost:5173"
    groq_api_key: SecretStr = SecretStr("")
    groq_model: str = "openai/gpt-oss-120b"
    youtube_api_key: SecretStr = SecretStr("")
    tavily_api_key: SecretStr = SecretStr("")

    @property
    def is_production(self) -> bool:
        return self.environment == "production" or "K_SERVICE" in os.environ

    @property
    def use_firestore(self) -> bool:
        return self.is_production or "GOOGLE_APPLICATION_CREDENTIALS" in os.environ

    @model_validator(mode="after")
    def require_strong_key(self):
        if self.is_production and len(self.admin_key.get_secret_value()) < 16:
            raise ValueError("ADMIN_KEY of 16+ characters is required in production")
        return self

@lru_cache
def get_settings() -> Settings:
    return Settings()
