from fastapi import APIRouter

from src.services.rag import ingest_docs, query_rag

router = APIRouter(prefix="/api/debug", tags=["debug"])


@router.post("/ingest")
def trigger_ingestion():
    """
    Triggers the ingestion of documents from the docs/ folder.
    """
    return ingest_docs()


@router.get("/query")
def test_query(text: str, k: int = 4):
    """
    Tests the RAG retrieval for a given query text.
    """
    results = query_rag(text, k)
    return {"query": text, "results": results}
