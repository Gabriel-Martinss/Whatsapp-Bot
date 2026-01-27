import requests
from src.core.config import settings
from src.core.logging import get_logger

logger = get_logger(__name__)

class Waha:
    def __init__(self):
        self.api_url = settings.WAHA_API_BASE_URL
        self.api_key = settings.WAHA_API_KEY

    def _get_headers(self):
        headers = {
            "Content-Type": "application/json",
        }
        if self.api_key:
            headers["X-Api-Key"] = self.api_key
        return headers

    def send_message(self, chat_id: str, message: str, session: str = "default"):
        url = f"{self.api_url}/api/sendText"
        payload = {
            "session": session,
            "chatId": chat_id,
            "text": message,
        }
        try:
            requests.post(url, json=payload, headers=self._get_headers())
        except Exception as e:
            logger.error(f"Error sending message: {e}")

    def start_typing(self, chat_id: str, session: str = "default"):
        url = f"{self.api_url}/api/startTyping"
        payload = {"session": session, "chatId": chat_id}
        try:
            requests.post(url, json=payload, headers=self._get_headers())
        except Exception as e:
            logger.error(f"Error start typing: {e}")

    def stop_typing(self, chat_id: str, session: str = "default"):
        url = f"{self.api_url}/api/stopTyping"
        payload = {"session": session, "chatId": chat_id}
        try:
            requests.post(url, json=payload, headers=self._get_headers())
        except Exception as e:
            logger.error(f"Error stop typing: {e}")

    def start_session(self, webhook_url: str, session: str = "default"):
        url = f"{self.api_url}/api/sessions"
        session_url = f"{self.api_url}/api/sessions/{session}"

        payload = {
            "name": session,
            "config": {
                "webhooks": [
                    {
                        "url": webhook_url,
                        "events": ["message", "session.status"],
                    }
                ]
            },
        }

        try:
            # Check if session exists
            get_response = requests.get(session_url, headers=self._get_headers())

            if get_response.status_code == 200:
                data = get_response.json()
                current_webhooks = (data.get("config") or {}).get("webhooks", [])
                if current_webhooks and current_webhooks[0].get("url") == webhook_url:
                    logger.info(f"WAHA Session {session} already configured.")
                    return

                logger.info(f"Updating WAHA session {session} config...")
                requests.put(session_url, json=payload, headers=self._get_headers())
                return

        except Exception as e:
            logger.error(f"Error checking session: {e}")

        # If we reach here, create new
        logger.info(f"Creating WAHA session {session}...")
        try:
            requests.post(url, json=payload, headers=self._get_headers())
        except Exception as e:
            logger.error(f"Error creating session: {e}")
