from pydantic_settings import BaseSettings
from pathlib import Path


class Settings(BaseSettings):
    SECRET_KEY: str = "change-me-in-production"
    DATABASE_URL: str = "sqlite+aiosqlite:///./research_assistant.db"
    CHROMA_PERSIST_DIR: str = "./vectorstore"
    PDF_CPA_DIR: str = ""
    PDF_THEORY_DIR: str = ""
    CLAUDE_CLI_TIMEOUT: int = 300
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 1440  # 24 hours
    ALGORITHM: str = "HS256"
    CLAUDE_MODEL: str = "sonnet"  # "sonnet" for speed, "opus" for depth
    CHUNK_SIZE: int = 1000
    CHUNK_OVERLAP: int = 200

    model_config = {"env_file": ".env", "env_file_encoding": "utf-8"}


settings = Settings()
