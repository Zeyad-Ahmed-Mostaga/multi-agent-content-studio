
from dotenv import load_dotenv

load_dotenv()

from functools import lru_cache
from pydantic import SecretStr
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    GROQ_API_KEY: SecretStr
    TAVILY_API_KEY: SecretStr

    SUPERVISOR_MODEL: str = "openai/gpt-oss-120b"
    RESEARCHER_MODEL: str = "openai/gpt-oss-120b"
    COPYWRITER_MODEL: str = "openai/gpt-oss-20b"

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore",
    )


@lru_cache()
def get_settings() -> Settings:
    return Settings()
