import os
import glob
from typing import List

from langchain_postgres import PGVector
from langchain_core.documents import Document
from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_community.document_loaders import TextLoader

from src.core.config import settings
from src.services.embeddings import get_embeddings


def get_vectorstore():
    """
    Returns the PGVector vector store instance.
    """
    embeddings = get_embeddings()
    return PGVector(
        embeddings=embeddings,
        collection_name="whatsapp_rag",
        connection=settings.POSTGRES_CONNECTION_STRING,
        use_jsonb=True,
    )


def ingest_docs():
    """
    Loads text files from RAG_DOCS_DIR, splits, and indexes them.
    """
    docs_dir = settings.RAG_DOCS_DIR
    if not os.path.exists(docs_dir):
        os.makedirs(docs_dir)
        return {"status": "empty", "message": f"{docs_dir} created but empty."}

    # Load all .txt files
    documents: List[Document] = []
    files = glob.glob(os.path.join(docs_dir, "*.txt"))
    
    if not files:
         return {"status": "empty", "message": "No .txt files found in docs/."}

    for file_path in files:
        try:
            loader = TextLoader(file_path, encoding='utf-8')
            documents.extend(loader.load())
        except Exception as e:
            print(f"Error loading {file_path}: {e}")

    # Split
    text_splitter = RecursiveCharacterTextSplitter(chunk_size=1000, chunk_overlap=200)
    splits = text_splitter.split_documents(documents)

    if not splits:
        return {"status": "empty", "message": "No content to index."}

    # Index
    vectorstore = get_vectorstore()
    vectorstore.add_documents(splits)
    
    return {"status": "success", "count": len(splits), "files": len(files)}


def query_rag(query_text: str, k: int = 4):
    """
    Directly query the vector store for similar documents.
    """
    try:
        vectorstore = get_vectorstore()
        results = vectorstore.similarity_search(query_text, k=k)
        return [doc.page_content for doc in results]
    except Exception as e:
        print(f"RAG Query Error: {e}")
        return []
