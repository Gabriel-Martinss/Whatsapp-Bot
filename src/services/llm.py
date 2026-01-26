from langchain_openai import ChatOpenAI

from src.core.config import settings


def get_llm():
    """
    Returns a configured ChatOpenAI instance.
    The 'openai' library is used as a standard client for any compatible API.
    """
    return ChatOpenAI(
        api_key=settings.LLM_API_KEY,
        base_url=settings.LLM_BASE_URL,
        model=settings.LLM_MODEL,
        temperature=settings.LLM_TEMPERATURE,
    )
