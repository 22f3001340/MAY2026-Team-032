from pydantic_settings import BaseSettings, SettingsConfigDict
from typing import Optional

class Settings(BaseSettings):
    DATABASE_URL: str = "sqlite:///./libstack.db"
    CORS_ORIGINS: str = "http://localhost:5173"
    FINE_PER_DAY: float = 5.0
    smtp_email: Optional[str] = None
    smtp_password: Optional[str] = None
    gemini_api_key: Optional[str] = None

    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

settings = Settings()
