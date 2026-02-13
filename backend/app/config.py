from pydantic_settings import BaseSettings
from functools import lru_cache


class Settings(BaseSettings):
    # Application
    APP_NAME: str = "AI Calling Agent"
    APP_VERSION: str = "1.0.0"
    DEBUG: bool = True

    # Database
    DATABASE_URL: str = "postgresql+asyncpg://postgres:password@localhost:5432/calling_agent"

    # Redis
    REDIS_URL: str = "redis://localhost:6379/0"

    # JWT Auth
    SECRET_KEY: str = "your-secret-key-change-in-production"
    ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 30

    # Plivo
    PLIVO_AUTH_ID: str = ""
    PLIVO_AUTH_TOKEN: str = ""
    PLIVO_PHONE_NUMBER: str = ""
    PLIVO_WEBHOOK_URL: str = "https://your-domain.com/api/webhooks/plivo"

    # Voice AI
    WHISPER_MODEL: str = "large-v3"
    TTS_MODEL: str = "ai4bharat/indic-parler-tts"
    LLM_MODEL: str = "meta-llama/Llama-3.3-70B-Instruct"

    # Storage
    S3_BUCKET: str = "calling-agent-recordings"
    S3_ACCESS_KEY: str = ""
    S3_SECRET_KEY: str = ""
    S3_ENDPOINT: str = ""

    # Call Settings
    MAX_CALL_DURATION_SECONDS: int = 300
    CALL_RETRY_ATTEMPTS: int = 2
    PEAK_HOURS: list = [
        {"start": "11:00", "end": "13:30"},
        {"start": "18:00", "end": "20:00"}
    ]

    class Config:
        env_file = ".env"


@lru_cache()
def get_settings():
    return Settings()


settings = get_settings()
