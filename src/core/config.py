from pydantic_settings import BaseSettings, SettingsConfigDict
from dotenv import load_dotenv
import os

load_dotenv()

class Settings(BaseSettings):
    # App
    APP_HOST: str = "0.0.0.0"
    APP_PORT: int = 5000
    
    # WAHA
    WAHA_API_BASE_URL: str = "http://waha:3000"
    WAHA_API_KEY: str | None = None
    WAHA_WEBHOOK_URL: str = "http://api:5000/chatbot/webhook/"
    
    # LLM (Provider Agnostic)
    LLM_API_KEY: str | None = None
    LLM_BASE_URL: str | None = None
    LLM_MODEL: str = "gpt-3.5-turbo"
    LLM_TEMPERATURE: float = 0.7
    
    # RAG / Embeddings
    EMBEDDING_PROVIDER: str = "openai" # openai | huggingface
    EMBEDDING_MODEL: str = "text-embedding-3-small"
    RAG_DOCS_DIR: str = "docs"

    # Postgres Vector Store
    POSTGRES_SERVER: str = os.getenv("POSTGRES_SERVER", "db")
    POSTGRES_USER: str = os.getenv("POSTGRES_USER", "postgres")
    POSTGRES_PASSWORD: str = os.getenv("POSTGRES_PASSWORD", "postgres")
    POSTGRES_DB: str = os.getenv("POSTGRES_DB", "rag_db")
    POSTGRES_PORT: int = int(os.getenv("POSTGRES_PORT", 5432))

    @property
    def POSTGRES_CONNECTION_STRING(self) -> str:
        return f"postgresql+psycopg://{self.POSTGRES_USER}:{self.POSTGRES_PASSWORD}@{self.POSTGRES_SERVER}:{self.POSTGRES_PORT}/{self.POSTGRES_DB}"

    @property
    def POSTGRES_DSN(self) -> str:
        return f"postgresql://{self.POSTGRES_USER}:{self.POSTGRES_PASSWORD}@{self.POSTGRES_SERVER}:{self.POSTGRES_PORT}/{self.POSTGRES_DB}"
    
    model_config = SettingsConfigDict(
        env_file=".env",
        env_ignore_empty=True,
        extra="ignore"
    )

settings = Settings()
