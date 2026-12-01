
from functools import lru_cache

from langchain_groq import ChatGroq

from supervisor_multi_agent.config.settings import get_settings


@lru_cache
def get_supervisor_llm() -> ChatGroq:
    settings = get_settings()

    return ChatGroq(
        model=settings.SUPERVISOR_MODEL,
        api_key=settings.GROQ_API_KEY.get_secret_value(),
        temperature=0,
    )


@lru_cache
def get_researcher_llm() -> ChatGroq:
    settings = get_settings()

    return ChatGroq(
        model=settings.RESEARCHER_MODEL,
        api_key=settings.GROQ_API_KEY.get_secret_value(),
        temperature=0,
    )


@lru_cache
def get_copywriter_llm() -> ChatGroq:
    settings = get_settings()

    return ChatGroq(
        model=settings.COPYWRITER_MODEL,
        api_key=settings.GROQ_API_KEY.get_secret_value(),
        temperature=0.3,
    )
