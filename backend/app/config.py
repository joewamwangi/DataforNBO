from pydantic_settings import BaseSettings
from typing import List
import os


class Settings(BaseSettings):
    APP_NAME: str = "J Tech Global Lead Intelligence Platform"
    DEBUG: bool = True
    SECRET_KEY: str = "change-this-in-production"
    ALLOWED_ORIGINS: str = "http://localhost:3000,http://localhost:8000"

    DATABASE_URL: str = "postgresql+asyncpg://postgres:postgres@localhost:5432/jtech_leads"

    NVIDIA_API_KEY: str = ""
    NVIDIA_API_URL: str = "https://integrate.api.nvidia.com/v1"
    NVIDIA_MODEL: str = "meta/llama3-70b-instruct"

    SCRAPE_TIMEOUT: int = 30
    MAX_RETRIES: int = 3

    DEFAULT_PAGE_SIZE: int = 20
    MAX_PAGE_SIZE: int = 100

    class Config:
        env_file = ".env"
        case_sensitive = True

    @property
    def origins_list(self) -> List[str]:
        return [o.strip() for o in self.ALLOWED_ORIGINS.split(",")]


settings = Settings()
