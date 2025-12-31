from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    # App
    APP_HOST: str = "0.0.0.0"
    APP_PORT: int = 5000
    
    # WAHA
    WAHA_API_BASE_URL: str = "http://waha:3000"
    WAHA_API_KEY: str | None = None
    WAHA_WEBHOOK_URL: str = "http://api:5000/chatbot/webhook/"
    
    # LLM (Provider Agnostic)
    # Uses OpenAI-compatible API protocol (Works with OpenAI, DeepSeek, Gemini, vLLM, etc)
    LLM_API_KEY: str | None = None
    LLM_BASE_URL: str | None = None
    LLM_MODEL: str = "gpt-3.5-turbo" # Default, but can be overridden
    LLM_TEMPERATURE: float = 0.7
    
    model_config = SettingsConfigDict(
        env_file=".env",
        env_ignore_empty=True,
        extra="ignore"
    )

settings = Settings()
