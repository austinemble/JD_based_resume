"""Application configuration."""

from pydantic_settings import BaseSettings, SettingsConfigDict
from typing import Optional


class Settings(BaseSettings):
    """Application settings loaded from environment variables."""
    
    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8"
    )
    
    # Application
    app_name: str = "JD-Based Resume Editor"
    app_version: str = "0.1.0"
    debug: bool = False
    
    # API
    api_prefix: str = "/api"
    
    # CORS
    cors_origins: list[str] = ["http://localhost:3000", "http://localhost:5173"]
    
    # OpenAI
    openai_api_key: Optional[str] = None
    openai_model: str = "gpt-4-turbo-preview"
    
    # Scraping
    scrape_timeout: int = 30000  # milliseconds
    allowed_jd_domains: list[str] = [
        "linkedin.com",
        "indeed.com",
        "glassdoor.com",
        "monster.com",
        "ziprecruiter.com",
        "lever.co",
        "greenhouse.io",
        "workday.com",
        "smartrecruiters.com",
    ]


settings = Settings()

