# Purpose: Centralize all configuration
# Key settings: DATABASE_URL, LLM_API_KEYS, FILE_STORAGE

from pydantic_settings import BaseSettings

class Settings(BaseSettings):
    # Database
    # Use port 5433 to avoid conflict with local PostgreSQL on 5432
    DATABASE_URL: str = "postgresql://amendment_user:dev_password_123@127.0.0.1:5433/amendment_copilot"
    
    # LLM
    OPENAI_API_KEY: str = ""
    ANTHROPIC_API_KEY: str = ""
    DEFAULT_LLM_PROVIDER: str = "openai"  # or "anthropic"
    
    # File Storage
    UPLOAD_DIR: str = "./uploads"
    MAX_FILE_SIZE_MB: int = 50
    
    # API
    API_V1_PREFIX: str = "/api/v1"
    
    class Config:
        env_file = ".env"

settings = Settings()


