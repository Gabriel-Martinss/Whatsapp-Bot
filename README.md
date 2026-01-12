# WhatsApp RAG Chatbot

This is an AI-powered WhatsApp Chatbot built with **FastAPI**, **LangChain**, and **PostgreSQL (pgvector)**. It uses **WAHA** (WhatsApp HTTP API) for WhatsApp integration.

## Features

*   **RAG (Retrieval-Augmented Generation)**: Answers questions based on documents in the `docs/` folder.
*   **Persistent Memory**: Remembers conversation history using Postgres-backed LangGraph checkpoints.
*   **Business Logging**: Logs all chat messages and sessions to the database for analytics.
*   **Vector Search**: Uses `pgvector` for efficient semantic search.
*   **Robust Architecture**: 
    *   **API**: FastAPI service handling webhooks and logic.
    *   **DB**: PostgreSQL with `pgvector` extension.
    *   **WAHA**: Headless WhatsApp instance.

## Architecture

*   **src/main.py**: App entry point. Handles DB initialization and document ingestion on startup.
*   **src/api/webhook.py**: Receives messages from WAHA, logs them, and triggers the agent.
*   **src/agents/chat.py**: LangGraph agent with `PostgresSaver` for persistence.
*   **src/services/rag.py**: Handles document ingestion and vector retrieval.
*   **src/services/history.py**: Logs chat messages to Postgres.
*   **src/core/config.py**: Configuration via `.env`.

## Setup & Run

### 1. Prerequisites
*   Docker & Docker Compose

### 2. Configuration
Create a `.env` file based on the example. **Crucial**: You must set strong passwords for WAHA.

```env
# App
WAHA_API_BASE_URL=http://waha:3000
WAHA_WEBHOOK_URL=http://api:5000/chatbot/webhook/

# WAHA Authentication (MUST BE STRONG)
WAHA_API_KEY=your_secret_api_key
WAHA_DASHBOARD_USERNAME=admin
WAHA_DASHBOARD_PASSWORD=YourStrongPassword123!
WHATSAPP_SWAGGER_USERNAME=admin
WHATSAPP_SWAGGER_PASSWORD=YourStrongPassword123!

# Postgres
POSTGRES_SERVER=db
POSTGRES_USER=postgres
POSTGRES_PASSWORD=postgres
POSTGRES_DB=rag_db
POSTGRES_PORT=5432

# LLM (OpenAI Example)
LLM_API_KEY=sk-...
LLM_MODEL=gpt-4o-mini
```

### 3. Start
```bash
docker compose down -v  # Important to reset DB volume on first run or schema changes
docker compose up --build
```

### 4. Connect WhatsApp
*   Open [http://localhost:3000](http://localhost:3000)
*   Login with the **username** and **password** you set in `.env`.
*   Scan the QR Code.

## Documentation
*   Place your knowledge base text files (`.txt`) in the `docs/` directory.
*   They will be automatically ingested into the vector store when the application starts.

## Troubleshooting
*   **Login Failed**: Ensure you are using the specific `WAHA_DASHBOARD_USERNAME` and `WAHA_DASHBOARD_PASSWORD` from your `.env`. Defaults like 'admin'/'admin' are often rejected by WAHA security policies.
*   **Empty Responses**: Check if `docs/` has content and if ingestion ran in the logs (`Started auto-ingestion...`).
