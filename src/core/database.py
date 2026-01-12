from langchain_postgres import PGVector
from src.core.config import settings
from src.services.embeddings import get_embeddings

def init_db():
    """
    Initializes the database schema for Vector Search.
    Creates necessary tables and extensions if they don't exist.
    """
    print("Initializing Database Schema...")
    try:
        # We temporarily instantiate PGVector just to use its setup methods
        # This acts as a Schema Migration step
        embeddings = get_embeddings()
        vectorstore = PGVector(
            embeddings=embeddings,
            collection_name="whatsapp_rag",
            connection=settings.POSTGRES_CONNECTION_STRING,
            use_jsonb=True,
        )
        
        vectorstore.create_tables_if_not_exists()
        vectorstore.create_collection()
        print("Database Schema Initialized Successfully.")
        
    except Exception as e:
        print(f"Database Initialization Error: {e}")
        # We don't raise here to allow the app to start even if DB is flaky, 
        # though ideally we should fail fast depending on requirements.
