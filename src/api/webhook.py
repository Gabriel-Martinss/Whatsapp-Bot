import random
import time
import threading

from fastapi import APIRouter, Body
from src.services.waha import Waha
from src.agents.chat import chat_agent

router = APIRouter()


def process_message(chat_id: str, message_text: str):
    """
    Process message in background to avoid blocking the webhook.
    """
    waha = Waha()
    waha.start_typing(chat_id)
    
    try:
        # Invoke AI Agent
        result = chat_agent.invoke({"message": message_text})
        response_text = result['response']
        
        # Simulate thinking time (optional, can be removed if LLM is slow enough)
        # time.sleep(random.uniform(1, 3)) 

        waha.send_message(chat_id, response_text)
        
    except Exception as e:
        print(f"Error processing message: {e}")
        waha.send_message(chat_id, "Sorry, I encountered an error processing your request.")
    finally:
        waha.stop_typing(chat_id)


@router.post('/chatbot/webhook/')
def webhook(data: dict = Body(...)):
    print(f'EVENT RECIEVED: {data}')
    
    # 1. Filter Events
    event_type = data.get('event')
    if event_type != 'message':
        return {'status': 'ignored', 'reason': f'Event {event_type} ignored'}
    
    payload = data.get('payload', {})
    
    # 2. Extract Data
    chat_id = payload.get('from')
    message_text = payload.get('body')
    from_me = payload.get('fromMe')
    
    if not chat_id:
        return {'status': 'ignored', 'reason': 'No chat_id found'}
        
    if from_me:
        return {'status': 'ignored', 'reason': 'Message from me'}

    if not message_text:
         return {'status': 'ignored', 'reason': 'No message text'}

    # 3. Process in background (Fire and Forget)
    threading.Thread(
        target=process_message, 
        args=(chat_id, message_text),
        daemon=True
    ).start()

    return {'status': 'processing'}
