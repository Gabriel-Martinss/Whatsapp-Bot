# AGENTS

## Mission for Agentic Readers
- This document orients agentic collaborators to the WhatsApp RAG chatbot workspace so that code, infra, and conventions travel with every iteration.
- Read it before any automated edit so that you know how to start services, where to look for the RAG pipeline, and how to respect existing style.
- Keep it concise but wide enough to cover tooling, conventions, and safety guidelines; update it whenever you introduce new infrastructure or patterns.

## High-Level Layout
- `src/main.py` wires FastAPI, launches the background ingestion thread, and spins up a WAHA session thread inside the `lifespan` context.
- `src/api/webhook.py` is the webhook entrypoint; it validates WAHA webhooks, filters events, and processes user messages in detached threads.
- `src/api/debug.py` exposes simple `/ingest` and `/query` endpoints for manual RAG testing without touching WAHA.
- `src/agents/chat.py` composes LangGraph state, binds a persistence-focused `PostgresSaver`, and exposes the compiled agent as `chat_agent`.
- `src/services/` contains helpers for embeddings, LLM configuration, RAG ingestion & querying, WAHA API calls, and message history persistence.
- `src/core/config.py` centralizes `BaseSettings` configuration; the shared `settings` object cocoons all other modules with env-driven values.
- `docker/` holds the Dockerfile used by the API service, and `docker-compose.yml` orchestrates WAHA, the FastAPI API, and the pgvector Postgres instance.
- `docker/init.sql` creates the pgvector extensions, LangChain tables, and telemetry tables expected by LangGraph/our logging helpers.
- Knowledge-base `.txt` files go into `docs/` so the ingestion routine can load and split them automatically at startup.

## Environment Setup
- Provision a virtual environment (the repo includes `venv/`, but you can run `python -m venv .venv` if you prefer) before installing requirements.
- Install runtime dependencies with `python -m pip install --upgrade pip` and `python -m pip install -r requirements.txt` from the repo root.
- Populate `.env` with sensitive keys (WAHA creds, Postgres passwords, OpenAI key) before starting any service; `src/core/config.py` loads `.env` via `dotenv`.
- Committed config is minimal; add only sanitized `.env.example` entries if you need to share defaults.
- Any env-var change must be followed by a service restart (`docker compose restart api` or rerunning `uvicorn`) so the new values are picked up.

## Config & Secrets Hygiene
- Keep `.env` out of source control; the shared `settings` object silently ignores unknown keys but will throw at runtime if required secrets are missing.
- Whenever you add a new configuration key, declare it in `Settings` and optionally expose it via `.env.example` so other agents know how to populate it.
- When sharing credentials with collaborators, prefer encrypted secret managers or provide temporary files that the receiving agent deletes after use.

## Document & Knowledge Base Management
- Drop knowledge base `.txt` files into `docs/`; ingestion scans that directory and splits content using `RecursiveCharacterTextSplitter(chunk_size=1000, chunk_overlap=200)`.
- Empty directories trigger a friendly message (`{status: "empty", message: "docs created but empty"}`) instead of failing the startup job.
- Keep documents simple (UTF-8 plain text) and ensure each file contains only a single topic to keep chunked contexts coherent.
- When ingestion throws (e.g., `TextLoader` errors), the exception is printed but ingestion continues; inspect logs for the flawed file and fix manually.
- After adding or editing files, rerun `/api/debug/ingest` or restart the FastAPI app so the vector store reflects the new content.

## Build & Run (Docker-centric)
- Use `docker compose down -v` to stop containers and purge Postgres/pgvector volumes before a clean run or a schema reset.
- Run `docker compose up --build` to rebuild the API container, start the WAHA service, and launch Postgres with `docker/init.sql` preloaded.
- For a detached workflow, append `--detach` and tail logs with `docker compose logs -f api` as needed.
- Restart only the API container with `docker compose restart api` after code changes if you do not need to bounce WAHA or Postgres.
- When you modify the vector schema or the init script, rerun `docker compose down -v` to ensure pgvector/collections start fresh.

## Build & Run (Local / Non-Docker)
- Point `POSTGRES_DSN` in your `.env` to a Postgres that exposes the pgvector extension (the docker setup listens on host 5433 by default).
- Run `python -m uvicorn src.main:app --host 0.0.0.0 --port 5000 --reload` from the repo root after activating your venv to mirror the container command.
- Use the `/api/debug/ingest` endpoint or restart the app to trigger ingestion manually when you add or update documents.
- Check the WAHA dashboard at `http://localhost:3000` (or the host you configured) to scan the QR code and watch session events.

## Lint & Test Commands
- The repo currently does not ship formal linting scripts, but you can lean on standard Python tooling (`ruff`, `black`, `pylint`) against `src/` and any test directories you add.
- Add `pytest` to `requirements.txt` or install it manually (`python -m pip install pytest`) to ensure consistent execution across collaborators.
- Run the entire suite (once tests exist) with `python -m pytest tests` from the repo root.
- To focus a single file, run `python -m pytest tests/test_file.py` (replace with the actual module path).
- To run a single test case, use the node path syntax: `python -m pytest tests/test_file.py::test_name` or `python -m pytest path/to/module.py::TestClass::test_name`.
- If you use coverage, prefer `python -m pytest --cov=src tests --cov-report=term` so coverage reports stay local.

## Testing Considerations
- Treat tests as orthogonal to dockerized workflows; you can run them without spinning up WAHA by mocking external services.
- Use database fixtures for `chat_sessions`/`chat_messages` if you ever add unit tests that touch Postgres; keep them isolated behind transactions and rollbacks.
- When writing RAG tests, seed `docs/` with sample `.txt` files and call `src.services.rag.ingest_docs()` to guarantee deterministic vectors.
- Document new tests in this file so subsequent agents know about the new commands or fixture paths.

## Available Scripts (Non-Test)
- `python src/main.py` is not the normal entry point; prefer `uvicorn src.main:app` so FastAPI picks up `lifespan` and the routers.
- For manual ingestion without WAHA traffic, post to `/api/debug/ingest` (the fastapi router will run `src.services.rag.ingest_docs`).

## Code Style & Guidelines

### Imports and Module Layout
- Follow the standard library → third-party → local import grouping practiced in `src/main.py` and `src/services/*`.`
- Keep imports sorted within each group and avoid unused imports; linting tools like `ruff` can catch violations.
- Prefer fully qualified relative imports (`from src.services import x`) so we avoid weird package resolution issues inside containers.
- Keep blank lines between import groups and between top-level functions or class definitions (observe the spacing in `src/api/webhook.py`).

### Formatting & Syntax
- Use 4 spaces for indentation, no tabs; this matches every Python file currently in the repo.
- Keep line lengths readable (< 100 chars when possible) and break long strings over multiple lines with implicit concatenation or but use parentheses to avoid `
- Include a blank line between logical sections (docstrings, setup code, returns). For example, `build_agent` in `src/agents/chat.py` separates setup steps with blank lines.
- Favor literal strings for docstrings and inline comments; prefer `"""` docstrings on all public functions or helpers that others will consume.

### Typing & Signatures
- Use explicit type hints for public/util functions (see `log_message(chat_id: str, role: str, content: str, model: str = None)`).
- Keep return type annotations when it clarifies behavior, even if the body only returns simple dicts or primitive values.
- Avoid overly complex annotations; simple `List[str]` or `str | None` is preferred over nested `Union[Optional[...]]` semantics.

### Naming Conventions
- Prefer `snake_case` for functions, variables, and module-level helpers (`process_message`, `log_message`, `ensure_session`).
- Use `PascalCase` for classes (`Waha`, `Settings`).
- Keep constants (like `chat_prompt`) lowercase unless they are true configuration constants that warrant `UPPER_SCREAMING_CASE`.
- Name boolean flags descriptively (e.g., `from_me`, `session_id`) so middleware logic remains readable.

### Error Handling & Logging
- Wrap external calls (HTTP requests, DB interactions, LangChain invocations) in `try`/`except` to prevent traceback leakage in production threads.
- Use `print` (as this repo does) when logging from scripts, but adopt structured logging or `logging` module as soon as you need to aggregate or filter logs.
- Do not swallow exceptions silently; always provide context (`print(f"Error ensuring session for {chat_id}: {e}")`). If an error is fatal, re-raise after logging or propagate a clear message.
- When skipping work (e.g., no documents to ingest), return descriptive dicts (`{"status": "empty", "message": ...}`) instead of silent `None`.

### Concurrency & Threading
- Webhook processing runs in daemon threads; keep shared state enclosed in thread-safe structures (`threading.Thread(..., daemon=True)`).
- Avoid global mutable state; store configuration in `settings` (which is immutable after instantiation) and keep caches inside thread-safe constructs.
- When spinning background tasks, ensure they catch exceptions to avoid silent thread exits (see `lifespan`'s `background_setup`).

### Database & Persistence Patterns
- All DB access flows through `psycopg` connections with `autocommit=True` and context managers to close cursors promptly.
- Use parameterized queries (`cur.execute(sql, params)`) to prevent SQL injection and to keep `psycopg` from needing manual quoting.
- Keep schema and seeding SQL in `docker/init.sql`; referencing these tables from `history.py` and other services avoids implicit migrations.
- If you add new tables, update `init.sql` and rerun `docker compose down -v && docker compose up --build` to ensure the new schema is applied.

### RAG / Embeddings / LLM Integration
- Encapsulate provider choices in config (see `src/services/embeddings.py`, which switches on `settings.EMBEDDING_PROVIDER`).
- Prefer small helper functions that read from `settings`; never hardcode secrets or provider-specific URLs directly inside services.
- Pass context to the LangChain prompt via `chain.invoke` with both `messages` and extra arguments so stability is predictable.
- Log or `print` retrieved docs and context during development (`print(f"DEBUG: Retrieved docs").`); remove these prints or gate them with a debug flag before productionizing.

### WAHA Integration
- The WAHA client is a simple HTTP wrapper; ensure the `X-Api-Key` header is attached whenever `settings.WAHA_API_KEY` exists.
- When updating WAHA sessions, `requests.get`/`patch` operations guard against duplicates by fetching the current config before `requests.put`.
- Catch `requests.exceptions.RequestException` separately when checking session existence so we can distinguish network errors from HTTP errors.

## Database & Vector Store Notes
- `docker/init.sql` provisions vector extensions (`vector`, `uuid-ossp`) plus LangChain collection/embedding tables that the PGVector driver expects.
- Business tables like `chat_sessions`, `chat_messages`, `system_events`, and `model_pricing` are created on startup and used by `src/services/history.py`.
- `chat_messages` captures telemetry fields (`tokens_prompt`, `tokens_completion`, `cost_usd`, `model_used`) so update logging code alongside schema changes.
- Pricing data is upserted in `init.sql`; keep it in sync if you add new models or change existing fees.

## Operational Notes
- Document ingestion monitors `docs/*.txt`; pushing new files requires a restart (or hitting `/api/debug/ingest`).
- Vector-space production uses `langchain_postgres.PGVector` with JSONB metadata; the collection name is `whatsapp_rag` and stored via `settings.POSTGRES_CONNECTION_STRING`.
- LangGraph persistence relies on `postgres_pool.ConnectionPool` plus `PostgresSaver`; the pool uses `max_size=20` for concurrency.
- WAHA session polling is supervised by a background thread that retries every 5 seconds on failure (see `start_waha_session`).
- FastAPI routers congregate under `app.include_router`; each router should declare its prefix/tag as needed.

## Cursor / Copilot Rules
- No `.cursor/rules/` or `.cursorrules` directory exists in this repo at the moment, so there are no Cursor-specific guardrails to enforce.
- There is no `.github/copilot-instructions.md`, so Copilot instructions are not part of the current workflow; revisit this section whenever such files are added.

## Recommended Next Steps for Agents
- After you finish a change, run `docker compose logs -f api` (if running containers) or `python -m pytest tests` (when tests exist) to verify behavior.
- Keep this AGENTS.md in sync with infra changes; add new commands or style notes here so future agents have a single source of truth.
