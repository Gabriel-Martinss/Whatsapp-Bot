from unittest.mock import MagicMock, patch
from langchain_core.documents import Document
from src.services.rag import ingest_docs, query_rag, get_vectorstore

def test_get_vectorstore(settings_override):
    """Test get_vectorstore instantiation."""
    with patch("src.services.rag.get_embeddings") as mock_embed:
        # PGVector is already mocked globally in conftest, but we can verify it's called
        # However, to verify 'get_vectorstore' logic, we just run it.
        # But 'PGVector' is mocked in conftest as 'langchain_postgres.PGVector'.
        # In rag.py: 'from langchain_postgres import PGVector'.
        # Since conftest patched the module attribute, rag.py import should see the mock?
        # No, rag.py imports it at top level. If rag.py was imported BEFORE conftest patch, it has the real class.
        # But we patched it in conftest imports.
        # Let's verify results.
        vs = get_vectorstore()
        assert vs is not None

def test_ingest_docs_success(settings_override):
    """Test successful ingestion."""
    mock_files = ["doc1.txt"]
    doc = Document(page_content="content", metadata={"source": "doc1.txt"})
    
    with patch("os.path.exists", return_value=True):
        with patch("glob.glob", return_value=mock_files):
            with patch("src.services.rag.TextLoader") as mock_loader:
                mock_loader.return_value.load.return_value = [doc]
                
                # patch get_vectorstore internals since we want to test ingest_docs logic calling it?
                # Actually, if we use real get_vectorstore (which calls mocked PGVector), it's fine.
                # But to allow 'get_vectorstore' to return a specific mock we control:
                with patch("src.services.rag.get_vectorstore") as mock_get_vs:
                    mock_vs = MagicMock()
                    mock_get_vs.return_value = mock_vs
                    
                    result = ingest_docs()
                    
                    assert result["status"] == "success"
                    assert result["files"] == 1
                    mock_vs.add_documents.assert_called_once()

def test_ingest_docs_exception_file(settings_override):
    """Test exception during file loading."""
    mock_files = ["doc1.txt"]
    
    with patch("os.path.exists", return_value=True):
        with patch("glob.glob", return_value=mock_files):
            with patch("src.services.rag.TextLoader") as mock_loader:
                mock_loader.return_value.load.side_effect = Exception("Load error")
                
                result = ingest_docs()
                # Empty documents -> returns status empty because split_documents will be empty
                assert result["status"] == "empty"
                assert "No content to index" in result["message"]

def test_ingest_docs_split_failed(settings_override):
    """Test when splitting returns empty list."""
    mock_files = ["doc1.txt"]
    doc = Document(page_content="short", metadata={"source": "doc1.txt"})

    with patch("os.path.exists", return_value=True):
        with patch("glob.glob", return_value=mock_files):
            with patch("src.services.rag.TextLoader") as mock_loader:
                mock_loader.return_value.load.return_value = [doc]
                
                # Mock split_documents to return empty
                with patch("src.services.rag.RecursiveCharacterTextSplitter") as mock_splitter_cls:
                    mock_splitter = mock_splitter_cls.return_value
                    mock_splitter.split_documents.return_value = []
                    
                    result = ingest_docs()
                    assert result["status"] == "empty"
                    assert "No content to index" in result["message"]

def test_query_rag_success(settings_override):
    """Test query_rag success."""
    doc = Document(page_content="relevant info")
    
    with patch("src.services.rag.get_vectorstore") as mock_get_vs:
        mock_vs = MagicMock()
        mock_get_vs.return_value = mock_vs
        mock_vs.similarity_search.return_value = [doc]
        
        results = query_rag("query")
        
        assert len(results) == 1
        assert results[0] == "relevant info"

def test_query_rag_error(settings_override):
    """Test query_rag exception handling."""
    with patch("src.services.rag.get_vectorstore") as mock_get_vs:
        mock_get_vs.side_effect = Exception("DB Error")
        
        results = query_rag("query")
        
        assert results == []
