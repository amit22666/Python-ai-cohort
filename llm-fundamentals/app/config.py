from pydantic_settings import BaseSettings, SettingsConfigDict

LLM_BASE_URL = "https://api.groq.com/openai"


class Settings(BaseSettings):
    """Read from environment variables or .env. A missing value stops startup."""

    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

    api_key: str
    llm_model: str
