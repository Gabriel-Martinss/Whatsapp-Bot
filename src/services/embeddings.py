from langchain_huggingface import HuggingFaceEmbeddings
from langchain_openai import OpenAIEmbeddings

from src.core.config import settings


def get_embeddings():
    """
    Returns the configured Embeddings model.
    """
    provider = settings.EMBEDDING_PROVIDER.lower()

    if provider == "huggingface":
        # Default HF model if not specified: all-MiniLM-L6-v2
        model_name = (
            settings.EMBEDDING_MODEL or "sentence-transformers/all-MiniLM-L6-v2"
        )
        return HuggingFaceEmbeddings(model_name=model_name)

    elif provider == "openai":
        model_name = settings.EMBEDDING_MODEL or "text-embedding-3-small"
        return OpenAIEmbeddings(
            api_key=settings.LLM_API_KEY,
            base_url=settings.LLM_BASE_URL,  # Supports compatible providers
            model=model_name,
        )

    raise ValueError(f"Unknown embedding provider: {provider}")
