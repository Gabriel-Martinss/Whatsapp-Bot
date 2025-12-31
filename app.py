import time
import random

from contextlib import asynccontextmanager
import threading

from fastapi import FastAPI, Body

from services.waha import Waha


@asynccontextmanager
async def lifespan(app: FastAPI):
    def start_waha_session():
        waha = Waha()
        while True:
            try:
                waha.start_session(webhook_url='http://api:5000/chatbot/webhook/')
                print('WAHA SESSION STARTED')
                break
            except Exception as e:
                print(f'WAHA SESSION ERROR: {e}')
                time.sleep(5)
    
    # Run in a separate thread to not block startup if Waha is down
    threading.Thread(target=start_waha_session, daemon=True).start()
    yield


app = FastAPI(lifespan=lifespan)


@app.post('/chatbot/webhook/')
def webhook(data: dict = Body(...)):
    print(f'EVENTO RECEBIDO: {data}')
    
    # Only process message events
    event_type = data.get('event')
    if event_type != 'message':
        return {'status': 'ignored', 'reason': f'Event {event_type} ignored'}

    payload = data.get('payload', {})
    chat_id = payload.get('from')
    
    if not chat_id:
         return {'status': 'ignored', 'reason': 'No chat_id found'}

    waha = Waha()

    waha.start_typing(chat_id=chat_id)
    time.sleep(random.randint(3, 10))
    waha.send_message(
        chat_id=chat_id,
        message='Resposta Automática :)',
    )
    waha.stop_typing(chat_id=chat_id)

    return {'status': 'success'}

