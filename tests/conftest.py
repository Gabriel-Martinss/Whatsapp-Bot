import os
from unittest.mock import AsyncMock, MagicMock, patch

# Global Mocks to prevent DB connection at import time (src/agents/chat.py)
import psycopg_pool
import langgraph.checkpoint.postgres

# Patch ConnectionPool to avoid connecting during collection
psycopg_pool.ConnectionPool = MagicMock()
# Patch PostgresSaver to avoid setup() calls during collection
langgraph.checkpoint.postgres.PostgresSaver = MagicMock()

import langchain_postgres
langchain_postgres.PGVector = MagicMock()

import langgraph.graph
langgraph.graph.StateGraph = MagicMock()
langgraph.graph.END = MagicMock()
langgraph.graph.MessagesState = MagicMock()



import pytest
from src.core.config import settings

@pytest.fixture(scope="session", autouse=True)
def settings_override():
    """
    Override settings for testing.
    """
    # Override settings explicitly if needed
    # Since settings is a singleton instance, we can modify it
    settings.WAHA_API_KEY = "test-key"
    settings.RAG_DOCS_DIR = "tests/fixtures/docs"
    # Ensure no live calls
    os.environ["POSTGRES_HOST"] = "mock_host"
    
    yield

@pytest.fixture(scope="function")
def mock_db_pool():
    """
    Patches psycopg_pool.AsyncConnectionPool to yield a mock connection/cursor.
    Included for spec compliance (even if currently unused by sync code).
    Future-proofing for async refactor of database layer.
    """
    with patch("psycopg_pool.AsyncConnectionPool", new_callable=MagicMock) as mock_pool:
        mock_conn = AsyncMock()
        mock_cursor = AsyncMock()
        
        # Setup async context managers
        mock_pool.return_value.connection.return_value.__aenter__.return_value = mock_conn
        mock_conn.cursor.return_value.__aenter__.return_value = mock_cursor
        
        yield mock_pool

@pytest.fixture(scope="function")
def mock_waha_client():
    """
    Patches httpx.AsyncClient used in src/services/waha.py.
    Included for spec compliance.
    """
    with patch("httpx.AsyncClient", new_callable=AsyncMock) as mock_client:
        yield mock_client

@pytest.fixture(scope="function")
def mock_db_connection():
    """
    Patches psycopg.connect for synchronous history.py (Current Implementation).
    """
    with patch("src.services.history.psycopg.connect") as mock_connect:
        mock_conn = MagicMock()
        mock_cursor = MagicMock()
        
        # Setup context managers
        mock_connect.return_value.__enter__.return_value = mock_conn
        mock_conn.cursor.return_value.__enter__.return_value = mock_cursor
        
        yield mock_connect

@pytest.fixture(scope="function")
def mock_requests():
    """
    Patches requests for synchronous waha.py (Current Implementation).
    """
    with patch("src.services.waha.requests") as mock_req:
        yield mock_req
