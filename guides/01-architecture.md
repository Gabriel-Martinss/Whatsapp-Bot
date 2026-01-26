# System Architecture

**Current as of: Jan 2026**

## High-Level Overview

The system is a **WhatsApp RAG (Retrieval-Augmented Generation) Chatbot**. It uses the **WAHA (WhatsApp HTTP API)** to interface with WhatsApp, **FastAPI** to handle webhooks and logic, **PostgreSQL (pgvector)** for persistence and vector storage, and **LangGraph** for orchestration.

## Component Map

```mermaid
graph TD
    User((WhatsApp User)) <--> WAHA[WAHA Service]
    WAHA <-->|Webhooks/API| API[FastAPI Service]
    API <-->|State/Vectors| DB[(PostgreSQL + pgvector)]
    API <-->|Inference| LLM[LLM Provider (OpenAI)]
    
    subgraph "FastAPI Service"
        Webhook[Webhook Endpoint]
        Agent[LangGraph Agent]
        Ingest[Document Ingestion]
    end
```

## Services

### 1. API (`src/`)
-   **Type**: Python / FastAPI
-   **Role**: Core business logic, RAG orchestration, webhook handling.
-   **Key Files**:
    -   `src/main.py`: Entry point, lifespan management.
    -   `src/api/webhook.py`: Handles incoming WhatsApp messages.
    -   `src/agents/chat.py`: Defines the LangGraph agent structure.
    -   `src/services/rag.py`: RAG logic (retrieval and generation).

### 2. WAHA (`devlikeapro/waha`)
-   **Type**: Docker Container (Third-party)
-   **Role**: Bridges WhatsApp Protocol to HTTP.
-   **Configuration**: Accessed via `http://waha:3000`. Authenticated via `WAHA_API_KEY`.

### 3. Database (`postgres:16`)
-   **Type**: PostgreSQL with `pgvector` extension.
-   **Role**:
    -   **Vector Store**: Stores document embeddings for RAG (`langchain_pg_embedding`).
    -   **Persistence**: Stores chat history and agent state (`checkpoints`, `chat_sessions`).
    -   **Business Data**: Message logs, pricing tracking.

## Data Flow

### 1. Message Inflow
1.  User sends message on WhatsApp.
2.  WAHA sends POST request to `API` at `/chatbot/webhook/`.
3.  `webhook.py` validates payload and spawns a background thread.

### 2. Processing (The Agent)
1.  **Context Loading**: `LangGraph` loads conversation history from Postgres.
2.  **Retrieval**: If needed, `rag.py` queries `pgvector` for relevant docs.
3.  **Generation**: LLM generates response based on history + context.
4.  **State Save**: New state is checkpointed to Postgres.

### 3. Response Outflow
1.  Agent generates text response.
2.  `waha.py` service sends POST to WAHA API.
3.  WAHA delivers message to user.

## Infrastructure

### Docker (Production/Default)
-   Orchestrated via `docker-compose.yml`.
-   Networks: All services share a default bridge network.
-   Volumes: `postgres_data` persists DB state.

### Local Development
-   **API**: Runs locally via `uvicorn`.
-   **DB**: Runs via Docker (port mapped to 5433 to avoid conflicts).
-   **WAHA**: Runs via Docker.
-   **Env**: `.env` file manages configuration (not committed).
