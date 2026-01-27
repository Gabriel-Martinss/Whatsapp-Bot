from unittest.mock import MagicMock, patch
from fastapi.testclient import TestClient
from src.main import app
from src.api.webhook import process_message
from src.core.config import settings

client = TestClient(app)

# --- Tests for process_message ---

def test_process_message_success(mock_requests):
    """Test process_message logic."""
    mock_input = "Hello"
    chat_id = "user1"
    
    with patch("src.api.webhook.log_message") as mock_log:
        with patch("src.api.webhook.chat_agent.invoke") as mock_invoke:
            # Mock agent response
            mock_last_message = MagicMock()
            mock_last_message.content = "AI Response"
            mock_invoke.return_value = {"messages": [mock_last_message]}
            
            with patch("src.api.webhook.Waha") as mock_waha_cls:
                mock_waha = mock_waha_cls.return_value
                
                process_message(chat_id, mock_input)
                
                # Verify logging
                assert mock_log.call_count == 2 # User + AI
                mock_log.assert_any_call(chat_id, "user", mock_input)
                # We check only arguments we care about, omitting model check if fragile
                # or verify it explicitly if we know it.
                # mock_log.assert_any_call(chat_id, "assistant", "AI Response", model="gpt-3.5-turbo")
                # Using call_args_list to inspect
                calls = mock_log.call_args_list
                assert calls[1][0] == (chat_id, "assistant", "AI Response") # Positional
                assert calls[1][1].get("model") == settings.LLM_MODEL
                
                # Verify Waha calls
                mock_waha.start_typing.assert_called_with(chat_id)
                mock_waha.send_message.assert_called_with(chat_id, "AI Response")
                mock_waha.stop_typing.assert_called_with(chat_id)

def test_process_message_empty_response(mock_requests):
    """Test process_message when agent returns no messages."""
    chat_id = "user1"
    
    with patch("src.api.webhook.log_message") as mock_log:
        with patch("src.api.webhook.chat_agent.invoke") as mock_invoke:
            # Mock empty response
            mock_invoke.return_value = {"messages": []}
            
            with patch("src.api.webhook.Waha") as mock_waha_cls:
                mock_waha = mock_waha_cls.return_value
                
                process_message(chat_id, "Hello")
                
                mock_waha.send_message.assert_called_with(
                    chat_id, "Sorry, I had trouble thinking of a response."
                )

def test_process_message_error(mock_requests):
    """Test process_message error handling."""
    with patch("src.api.webhook.log_message", side_effect=Exception("Log Fail")):
        with patch("src.api.webhook.Waha") as mock_waha_cls:
            mock_waha = mock_waha_cls.return_value
            
            process_message("user1", "Hello")
            
            # Verify error message sent
            mock_waha.send_message.assert_called_with("user1", "Sorry, I encountered an error processing your request.")
            mock_waha.stop_typing.assert_called_with("user1")

# --- Tests for Webhook Endpoint ---

def test_webhook_ignored_event():
    """Test ignoring non-message events."""
    response = client.post("/chatbot/webhook/", json={"event": "status.change"})
    assert response.status_code == 200
    assert response.json()["status"] == "ignored"

def test_webhook_ignored_no_chatid():
    """Test ignoring payload without chat_id."""
    payload = {"event": "message", "payload": {"body": "hi"}}
    response = client.post("/chatbot/webhook/", json=payload)
    assert response.json()["status"] == "ignored"
    assert "No chat_id" in response.json()["reason"]

def test_webhook_from_me():
    """Test ignoring messages from me."""
    payload = {
        "event": "message", 
        "payload": {"from": "user1", "body": "hi", "fromMe": True}
    }
    response = client.post("/chatbot/webhook/", json=payload)
    assert response.json()["status"] == "ignored"
    assert "Message from me" in response.json()["reason"]

def test_webhook_success_processing():
    """Test processing valid message (mocking thread)."""
    payload = {
        "event": "message", 
        "payload": {"from": "user1", "body": "hi", "fromMe": False}
    }
    
    with patch("threading.Thread") as mock_thread:
        response = client.post("/chatbot/webhook/", json=payload)
        
        assert response.status_code == 200
        assert response.json()["status"] == "processing"
        
        # Verify thread started
        mock_thread.assert_called_once()
        call_args = mock_thread.call_args[1]
        assert call_args["target"] == process_message
        assert call_args["args"] == ("user1", "hi")
