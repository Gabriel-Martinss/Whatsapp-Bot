from unittest.mock import MagicMock
from src.services.history import ensure_session, log_message

def test_ensure_session_success(mock_db_connection):
    """Test ensure_session properly inserts/upserts and returns ID."""
    mock_conn = mock_db_connection.return_value.__enter__.return_value
    mock_cursor = mock_conn.cursor.return_value.__enter__.return_value
    
    # Mocking RETURNING id
    mock_cursor.fetchone.return_value = (123,)
    
    session_id = ensure_session("chat123", "User")
    
    assert session_id == 123
    mock_cursor.execute.assert_called_once()
    args = mock_cursor.execute.call_args[0]
    assert "INSERT INTO chat_sessions" in args[0]
    assert args[1] == ("chat123", "User")

def test_ensure_session_error(mock_db_connection):
    """Test ensure_session handles exceptions."""
    mock_conn = mock_db_connection.return_value.__enter__.return_value
    mock_conn.cursor.side_effect = Exception("DB Down")
    
    session_id = ensure_session("chat123")
    
    assert session_id is None

def test_log_message_success(mock_db_connection):
    """Test log_message full flow."""
    mock_conn = mock_db_connection.return_value.__enter__.return_value
    mock_cursor = mock_conn.cursor.return_value.__enter__.return_value
    
    # Mock ensure_session query then log query
    # We need to distinguish calls. Since ensure_session is called internally,
    # it uses the same cursor mock if we are not careful, or a fresh one.
    # In 'ensure_session' it does `with get_db_connection()`.
    # In 'log_message' it does `with get_db_connection()`.
    # Our fixture mocks `connect` to return the SAME mock_conn object usually, 
    # unless we use side_effect to return different ones.
    # Default MagicMock returns same child for same attribute access unless reset.
    # So `mock_connect()` returns `conn`. `conn.cursor()` returns `cur`.
    
    # Let's customize return values for fetchone.
    # First call is inside ensure_session (fetch session id).
    # Second call is insert message (no fetch).
    
    mock_cursor.fetchone.side_effect = [(456,), None] 
    
    log_message("chat999", "user", "Hello")
    
    # Check calls
    assert mock_cursor.execute.call_count == 2
    
    # First call: ensure_session
    first_call_args = mock_cursor.execute.call_args_list[0][0]
    assert "INSERT INTO chat_sessions" in first_call_args[0]
    
    # Second call: log_message
    second_call_args = mock_cursor.execute.call_args_list[1][0]
    assert "INSERT INTO chat_messages" in second_call_args[0]
    assert second_call_args[1] == (456, "user", "Hello", None)

def test_log_message_no_session(mock_db_connection):
    """Test log_message early exit if session creation fails."""
    # Simulate fetchone returning None (ensure_session fails)
    # Actually ensure_session returns None if Exception or fetchone fails.
    # If fetchone returns None (e.g. no result from RETURNING?), ensure_session returns None.
    
    mock_conn = mock_db_connection.return_value.__enter__.return_value
    mock_cursor = mock_conn.cursor.return_value.__enter__.return_value
    mock_cursor.fetchone.return_value = None
    
    log_message("chat_fail", "user", "msg")
    
    # Should attempt to ensure session, fail, and NOT insert message
    assert mock_cursor.execute.call_count == 1
    assert "INSERT INTO chat_sessions" in mock_cursor.execute.call_args[0][0]

