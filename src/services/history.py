import psycopg
from src.core.config import settings
from src.core.logging import get_logger

logger = get_logger(__name__)

def get_db_connection():
    return psycopg.connect(conninfo=settings.POSTGRES_DSN, autocommit=True)


def ensure_session(chat_id: str, contact_name: str = None):
    """
    Ensures a chat session exists for the given chat_id.
    """
    try:
        with get_db_connection() as conn:
            with conn.cursor() as cur:
                # Upsert session
                cur.execute(
                    """
                    INSERT INTO chat_sessions (chat_id, contact_name)
                    VALUES (%s, %s)
                    ON CONFLICT (chat_id) 
                    DO UPDATE SET updated_at = NOW(), contact_name = COALESCE(EXCLUDED.contact_name, chat_sessions.contact_name)
                    RETURNING id
                """,
                    (chat_id, contact_name),
                )
                result = cur.fetchone()
                return result[0] if result else None
    except Exception as e:
        logger.error(f"Error ensuring session for {chat_id}: {e}")
        return None


def log_message(chat_id: str, role: str, content: str, model: str = None):
    """
    Logs a message to the database.
    """
    try:
        session_id = ensure_session(chat_id)
        if not session_id:
            logger.warning(f"Skipping log: No session found for {chat_id}")
            return

        with get_db_connection() as conn:
            with conn.cursor() as cur:
                cur.execute(
                    """
                    INSERT INTO chat_messages (session_id, role, content, model_used)
                    VALUES (%s, %s, %s, %s)
                """,
                    (session_id, role, content, model),
                )
    except Exception as e:
        logger.error(f"Error logging message: {e}")
