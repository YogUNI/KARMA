from pydantic_settings import BaseSettings, SettingsConfigDict
from typing import List


class Settings(BaseSettings):
    PROJECT_NAME: str = "KARMA API"
    VERSION: str = "1.0.0"
    API_V1_STR: str = "/api"
    ENVIRONMENT: str = "development"
    
    # CORS Origins (Bisa ditambah lewat env)
    CORS_ORIGINS: List[str] = [
        "http://localhost:4040",
        "http://localhost:5173",
        "http://127.0.0.1:4040",
        "http://127.0.0.1:5173",
    ]
    
    # Database URL
    DATABASE_URL: str = "postgresql+psycopg://karma_user:karma_pass@localhost:5432/karma"
    
    # JWT Settings
    JWT_SECRET: str = "supersecret_karma_key_for_development_only_change_in_production"
    JWT_ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 60
    
    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        case_sensitive=True,
        extra="ignore"
    )


settings = Settings()
