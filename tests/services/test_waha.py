from unittest.mock import MagicMock, patch
from src.services.waha import Waha

def test_waha_initialization(settings_override):
    """Test Waha initialization."""
    waha = Waha()
    assert waha.api_url is not None
    # We can assume defaults or overrides

def test_waha_send_message_success(mock_requests):
    """Test send_message success."""
    waha = Waha()
    waha.send_message("chat1", "Hello")
    
    mock_requests.post.assert_called_once()
    args = mock_requests.post.call_args
    assert args[0][0].endswith("/api/sendText")
    assert args[1]["json"]["chatId"] == "chat1"
    assert args[1]["json"]["text"] == "Hello"

def test_waha_send_message_error(mock_requests):
    """Test send_message error handling."""
    mock_requests.post.side_effect = Exception("Network Error")
    waha = Waha()
    
    # Should not raise
    waha.send_message("chat1", "Hello")

def test_waha_start_typing(mock_requests):
    """Test start_typing."""
    waha = Waha()
    waha.start_typing("chat1")
    
    mock_requests.post.assert_called_once()
    args = mock_requests.post.call_args
    assert args[0][0].endswith("/api/startTyping")

def test_waha_stop_typing(mock_requests):
    """Test stop_typing."""
    waha = Waha()
    waha.stop_typing("chat1")
    
    mock_requests.post.assert_called_once()
    args = mock_requests.post.call_args
    assert args[0][0].endswith("/api/stopTyping")

def test_waha_start_session_existing(mock_requests):
    """Test start_session where session exists and is configured."""
    mock_response = MagicMock()
    mock_response.status_code = 200
    mock_response.json.return_value = {
        "config": {
            "webhooks": [{"url": "http://api:5000/chatbot/webhook/"}]
        }
    }
    mock_requests.get.return_value = mock_response
    
    waha = Waha()
    waha.start_session("http://api:5000/chatbot/webhook/")
    
    mock_requests.get.assert_called_once()
    mock_requests.put.assert_not_called()
    mock_requests.post.assert_not_called()

def test_waha_start_session_update(mock_requests):
    """Test start_session where session exists but needs update."""
    mock_response = MagicMock()
    mock_response.status_code = 200
    mock_response.json.return_value = {
        "config": {
            "webhooks": [{"url": "http://other/url"}]
        }
    }
    mock_requests.get.return_value = mock_response
    
    waha = Waha()
    waha.start_session("http://api:5000/chatbot/webhook/")
    
    mock_requests.put.assert_called_once()

def test_waha_start_session_create(mock_requests):
    """Test start_session where session does not exist (404/error)."""
    # Fix import error simulation: 
    # The code catches requests.exceptions.RequestException.
    # Since we mocked src.services.waha.requests, we must define what RequestException is.
    mock_requests.exceptions.RequestException = Exception
    
    mock_requests.get.side_effect = Exception("Not Found")
    
    waha = Waha()
    waha.start_session("http://api:5000/chatbot/webhook/")
    
    # Should call post to create/start
    mock_requests.post.assert_called()
