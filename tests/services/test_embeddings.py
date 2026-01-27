from unittest.mock import MagicMock, patch
from src.core.config import settings
from src.services.embeddings import get_embeddings

def test_get_embeddings_openai(settings_override):
    """Test OpenAI embeddings."""
    settings.EMBEDDING_PROVIDER = "openai"
    with patch("src.services.embeddings.OpenAIEmbeddings") as mock_openai:
        get_embeddings()
        mock_openai.assert_called_once()

def test_get_embeddings_huggingface(settings_override):
    """Test HuggingFace embeddings."""
    settings.EMBEDDING_PROVIDER = "huggingface"
    with patch("src.services.embeddings.HuggingFaceEmbeddings") as mock_hf:
        get_embeddings()
        mock_hf.assert_called_once()
