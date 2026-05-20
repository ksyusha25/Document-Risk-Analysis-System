from pathlib import Path

from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict

ROOT_DIR = Path(__file__).resolve().parents[2]

class Settings(BaseSettings):
    PROJECT_NAME: str = 'Document Risk Analysis System'
    API_PREFIX: str = '/api/v1'
    DATABASE_URL: str = Field(..., description='Database connection URL from environment')
    SECRET_KEY: str = ''
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 30
    ML_MODEL_BASE_URL: str = 'http://localhost:11434'
    ML_MODEL_NAME: str = 'llama3.1:8b'
    CORS_ORIGINS: list[str] = [
        'http://localhost:3000',
        'http://localhost:5173',
        'http://localhost:8000',
        'http://127.0.0.1:8000',
    ]

    model_config = SettingsConfigDict(
        env_file=ROOT_DIR / '.env',
        env_file_encoding='utf-8',
    )

settings = Settings()
