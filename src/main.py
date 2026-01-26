import threading
import time
from contextlib import asynccontextmanager

from fastapi import FastAPI

from src.api.debug import router as debug_router
from src.api.webhook import router as webhook_router
from src.core.config import settings
from src.core.database import init_db
from src.services.waha import Waha


@asynccontextmanager
async def lifespan(app: FastAPI):
    # Run initialization and ingestion sequentially in background
    def background_setup():
        try:
            init_db()
            from src.services.rag import ingest_docs

            ingest_docs()
        except Exception as e:
            print(f"Startup Error: {e}")

    threading.Thread(target=background_setup, daemon=True).start()

    def start_waha_session():
        waha = Waha()
        while True:
            try:
                waha.start_session(webhook_url=settings.WAHA_WEBHOOK_URL)
                print("WAHA SESSION STARTED")
                break
            except Exception as e:
                print(f"WAHA SESSION ERROR: {e}")
                time.sleep(5)

    # Run in a separate thread to not block startup if Waha is down
    threading.Thread(target=start_waha_session, daemon=True).start()
    yield


app = FastAPI(lifespan=lifespan)
app.include_router(webhook_router)
app.include_router(debug_router)


if __name__ == "__main__":
    import uvicorn

    uvicorn.run(
        "src.main:app", host=settings.APP_HOST, port=settings.APP_PORT, reload=True
    )
