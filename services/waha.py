import os
import requests


class Waha:

    def __init__(self):
        self.__api_url = 'http://waha:3000'
        self.__api_key = os.getenv('WAHA_API_KEY')

    def _get_headers(self):
        return {
            'Content-Type': 'application/json',
            'X-Api-Key': self.__api_key,
        }

    def send_message(self, chat_id, message):
        url = f'{self.__api_url}/api/sendText'
        payload = {
            'session': 'default',
            'chatId': chat_id,
            'text': message,
        }
        requests.post(
            url=url,
            json=payload,
            headers=self._get_headers(),
        )

    def start_typing(self, chat_id):
        url = f'{self.__api_url}/api/startTyping'
        payload = {
            'session': 'default',
            'chatId': chat_id,
        }
        requests.post(
            url=url,
            json=payload,
            headers=self._get_headers(),
        )

    def stop_typing(self, chat_id):
        url = f'{self.__api_url}/api/stopTyping'
        payload = {
            'session': 'default',
            'chatId': chat_id,
        }
        requests.post(
            url=url,
            json=payload,
            headers=self._get_headers(),
        )

    def start_session(self, webhook_url):
        url = f'{self.__api_url}/api/sessions'
        session_url = f'{self.__api_url}/api/sessions/default'
        
        payload = {
            'name': 'default',
            'config': {
                'webhooks': [
                    {
                        'url': webhook_url,
                        'events': ['message', 'session.status'],
                    }
                ]
            }
        }
        
        # Check if session exists
        try:
            get_response = requests.get(session_url, headers=self._get_headers())
            if get_response.status_code == 200:
                data = get_response.json()
                # Check if webhook is already configured correctly
                current_webhooks = data.get('config', {}).get('webhooks', [])
                if current_webhooks and current_webhooks[0].get('url') == webhook_url:
                    print('WAHA Session already configured.')
                    return

                # If config is different, update it
                print('Updating WAHA session config...')
                requests.put(
                    url=session_url,
                    json=payload,
                    headers=self._get_headers(),
                )
                return
        except requests.exceptions.RequestException:
            pass

        # If not exists or error, try to create
        print('Creating WAHA session...')
        requests.post(
            url=url,
            json=payload,
            headers=self._get_headers(),
        )
