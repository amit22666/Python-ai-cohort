from langchain_core.language_models import BaseChatModel
from langchain_openai import ChatOpenAI
from pydantic import SecretStr
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """Read from environment variables or .env. A missing key stops startup."""

    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

    openai_api_key: SecretStr
    groq_api_key: SecretStr
    openai_model: str = "gpt-5-mini"


def openai_chat_model(settings: Settings) -> BaseChatModel:
    return ChatOpenAI(
        model=settings.openai_model,
        api_key=settings.openai_api_key,
        max_retries=5,
    )


def groq_chat_model(settings: Settings) -> BaseChatModel:
    # Groq's API is OpenAI compatible: same class, different base URL.
    return ChatOpenAI(
        base_url="https://api.groq.com/openai/v1",
        model="openai/gpt-oss-120b",
        api_key=settings.groq_api_key,
        temperature=0.9,
    )
