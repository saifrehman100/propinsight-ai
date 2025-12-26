from pydantic_settings import BaseSettings
from typing import List
from functools import lru_cache


class Settings(BaseSettings):
    """Application settings loaded from environment variables."""
    
    # API Configuration
    API_HOST: str = "0.0.0.0"
    API_PORT: int = 8000
    DEBUG: bool = True
    ALLOWED_ORIGINS: str = "http://localhost:3000"
    
    # Gemini AI
    GEMINI_API_KEY: str
    
    # Firebase
    FIREBASE_PROJECT_ID: str
    FIREBASE_PRIVATE_KEY: str
    FIREBASE_CLIENT_EMAIL: str
    
    # Redis
    REDIS_URL: str = "redis://localhost:6379"
    
    # Scraping
    SCRAPER_TIMEOUT: int = 30
    SCRAPER_MAX_RETRIES: int = 3
    USER_AGENT: str = "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36"
    
    # Cache TTL (seconds)
    CACHE_PROPERTY_TTL: int = 3600  # 1 hour
    CACHE_COMPARABLES_TTL: int = 86400  # 24 hours

    # Property data freshness (seconds)
    PROPERTY_FRESHNESS_THRESHOLD: int = 86400  # 24 hours - re-scrape if older
    
    @property
    def allowed_origins_list(self) -> List[str]:
        return [origin.strip() for origin in self.ALLOWED_ORIGINS.split(",")]
    
    class Config:
        env_file = "/Users/saif/propinsight-ai/backend/.env"
        case_sensitive = True


@lru_cache()
def get_settings() -> Settings:
    return Settings()
