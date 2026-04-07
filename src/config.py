from pydantic_settings import BaseSettings
from functools import lru_cache
from pydantic import ConfigDict


class Settings(BaseSettings):
    """Application settings loaded from environment variables"""

    model_config = ConfigDict(extra="ignore")

    langfuse_host: str = "http://localhost:3000"
    langfuse_public_key: str = ""
    langfuse_secret_key: str = ""

    tavily_api_key: str = ""

    default_model: str = "MiniMax"
    max_iterations: int = 3
    max_sources_per_iteration: int = 3
    max_content_length: int = 4000


@lru_cache
def get_settings() -> Settings:
    """Get cached settings instance"""
    return Settings()
