import random
import time
import threading

from fastapi import APIRouter, Body
from langchain_core.messages import HumanMessage

from src.services.waha import Waha
from src.agents.chat import chat_agent
from src.services.history import log_message
from src.core.config import settings

router = APIRouter()


def process_message(chat_id: str, message_text: str):
    """
    Process message in background to avoid blocking the webhook.
    """
    waha = Waha()
    waha.start_typing(chat_id)
    
    try:
        # Logging User Message
        log_message(chat_id, "user", message_text)

        # Use LangGraph with Memory
        # We pass the new message as a HumanMessage
        # We pass the 'thread_id' (chat_id) to isolate context
        config = {"configurable": {"thread_id": chat_id}}
        
        result = chat_agent.invoke(
            {"messages": [HumanMessage(content=message_text)]},
            config=config
        )
        
        # Result['messages'] contains the full history (or just the new ones depending on implementation)
        # We want the LAST message which is the AI response
        last_message = result['messages'][-1]
        response_text = last_message.content
        
        # Logging AI Response
        log_message(chat_id, "assistant", response_text, model=settings.LLM_MODEL)
        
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
