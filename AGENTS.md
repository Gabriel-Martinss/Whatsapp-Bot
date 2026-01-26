# AGENTS

## Mission for Agentic Readers
- Orient yourself before making edits so you understand how services start, how knowledge flows into WAHA, and where to find conventions.
- Keep this doc updated as new tooling, infra, or prompts appear; it should be the single-source summary for new agents.
- Use `guides/` for system documentation; it hosts additional operating notes, architecture diagrams, and onboarding checklists.

## High-Level Layout & Responsibilities
- `src/main.py` wires FastAPI, the ingestion background pump, and the WAHA session monitor inside the lifespan hooks.
- Routers live under `src/api/` with `webhook.py` validating WAHA events and dispatching user messages in daemon threads.
- `src/agents/chat.py` composes LangGraph/LangChain pieces and exposes `chat_agent` built around `PostgresSaver` persistence.
- Services (`src/services/`) hold helpers for embeddings, LLM config, WAHA HTTP pills, history persistence, and ingestion helpers.
- `src/core/config.py` exports the global `settings` object derived from `.env`/system envs via `pydantic.BaseSettings`.
- `docker/` hosts the Dockerfile, compose manifest, and `init.sql` schema scripts for Postgres + pgvector alignment.
- Knowledge artifacts live in `docs/` to be picked up by ingestion jobs; keep each `.txt` focused on a single topic.
- Tests, when added, belong under `tests/` with fixtures that mirror Postgres tables/embedding behaviors.

## Environment Setup & Secrets
- Create or activate a venv (`python -m venv .venv`, activate, then `pip install -r requirements.txt`).
- Keep `.env` out of source control; share secrets through secure channels and provide `.env.example` entries when adding new keys.
- Every config change requires a service restart (`docker compose restart api` or rerun `uvicorn` locally).
- Drop knowledge docs into `docs/`; the ingestion pipeline uses `RecursiveCharacterTextSplitter(chunk_size=1000, chunk_overlap=200)` so keep files readable.

## Guides & Documentation
- System documentation lives inside `guides/`; add architecture diagrams or onboarding notes there so new agents can self-serve.
- Update `guides/` whenever you add infra, scripts, or operational conventions that other agents will need to follow.
- Keep `docs/` ownership clear: each `.txt` should describe one topic to keep ingestion chunking stable.

## Ingestion & Knowledge Base Management
- The ingestion job splits documents with `chunk_size=1000`/`chunk_overlap=200`; keep prose simple to avoid truncating code snippets.
- If ingestion errors reference a specific file, fix the text, restart the service, and optionally rerun `/api/debug/ingest` for verification.
- After editing docs, rerun `python -m uvicorn src.main:app` (with `--reload`) to trigger ingestion change detection locally.
- When adding knowledge artifacts, update this AGENTS doc so agents know what to expect from the new content.

## Build & Run Commands
### Docker-centric workflow
- `docker compose down -v` to stop everything and reset volumes (useful after schema changes).
- `docker compose up --build` to rebuild the API + WAHA + Postgres stack with the latest code.
- `docker compose up --build --detach` + `docker compose logs -f api` for background runs.
- `docker compose restart api` to reload just the FastAPI container after code/config edits.

### Local / non-Docker workflow
- Ensure `POSTGRES_DSN` targets a pgvector-ready Postgres instance (default docker port 5433).
- Launch FastAPI locally with `python -m uvicorn src.main:app --host 0.0.0.0 --port 5000 --reload`.
- Hit `/api/debug/ingest` to refresh vectors without restarting the server.
- Visit the WAHA dashboard (`http://localhost:3000` by default) to scan the QR and watch session events.
- Tail logs with `python -m uvicorn src.main:app --host 0.0.0.0 --port 5000 --reload` plus `watch` (or `docker compose logs -f api`) for live feedback.

## Lint & Test Commands
- Linting is manual today; rely on `ruff`, `black`, and `pylint` against `src/` and `tests/`.
- Add `pytest` to requirements or install it via `python -m pip install pytest` before running tests.
- Run the full suite with `python -m pytest tests`.
- Run a single test file with `python -m pytest tests/test_file.py` (adjust path as needed).
- Execute one test case with the node selector: `python -m pytest tests/test_file.py::test_name` or `python -m pytest path/to/module.py::TestClass::test_name`.
- Use coverage when relevant: `python -m pytest --cov=src tests --cov-report=term` keeps reports local.

## Testing & Fixtures Notes
- Treat tests as isolated; mock WAHA requests and avoid spinning up real HTTP sessions whenever possible.
- Use transactional fixtures for `chat_sessions` / `chat_messages`: wrap `psycopg` connections in context managers with rollback/cleanup.
- Seed docs in `docs/` before RAG tests and call `src.services.rag.ingest_docs()` to guarantee deterministic vectors.
- Document new commands or fixtures here when you add them so future agents know how to exercise the feature.
- Prefer parametrized fixtures for repeated setups (e.g., pretend chats) so tests remain readable and DRY.

## Code Style & Guidelines
### Imports & Module Layout
- Group imports as `stdlib`, `third party`, then `local`, each block separated by one blank line.
- Keep imports sorted alphabetically inside each group; use fully qualified locals (`from src.services import ...`).
- Avoid unused imports; rely on `ruff`/`pylint` to catch them.

### Formatting & Syntax
- Use 4 spaces for indentation, avoid tabs, and keep wrap points under 100 chars except when readability demands an exception.
- Break long expressions using parentheses and implicit concatenation for strings.
- Add blank lines between logical blocks (docstrings, setup steps, returns); mirror the spacing used in `src/api/webhook.py` for readability.
- Docstrings should use triple quotes (`"""`) for public helpers, and inline comments should stay concise and necessary.
- Prefer multi-line assignments (with parentheses) over `` escapes or unwieldy string concatenation when dealing with prompts or SQL fragments.

### Typing & Signatures
- Public utilities should expose explicit hints (see `log_message(chat_id: str, role: str, content: str, model: str | None)`).
- Keep return annotations when they clarify outcomes even for dicts/primitives.
- Prefer `list[str]`, `str | None`, etc., over deeply nested `Union`/`Optional` chains.

### Naming Conventions
- Use `snake_case` for functions, helpers, and module-level variables (`process_message`, `log_message`).
- Apply `PascalCase` to classes (`Waha`, `Settings`) and `UPPER_SNAKE_CASE` only for true global constants.
- Name booleans descriptively (e.g., `from_me`, `is_final_chunk`) to keep conditionals explicit.

### Error Handling & Logging
- Wrap HTTP calls, Postgres work, and LangChain invocations in `try`/`except` so threads don’t exit silently.
- Print contextual error messages (e.g., `print(f"Error ensuring session {chat_id}: {e}")`) or switch to structured logging if you need filtering.
- Avoid silent swallow; if recovery isn’t possible, log context and re-raise.
- Use informative dicts (`{"status": "empty", "message": ...}`) rather than returning `None` when skipping actions.

### Concurrency & Threading
- Webhooks run inside daemon threads; keep shared state thread-safe and respect immutability on `settings`.
- Catch exceptions in background tasks (e.g., `lifespan.background_setup`) so they can restart gracefully instead of dying.

### Database & Persistence
- Access Postgres via `psycopg` with `autocommit=True`, parameterized queries, and explicit cursor/context managers.
- Keep schema/seeds in `docker/init.sql`; update both the script and your tests when you add tables.
- Rerun `docker compose down -v && docker compose up --build` after altering schema to recreate pgvector indexes.

### RAG & Embedding Workflows
- Encapsulate provider logic in `settings` (see `src/services/embeddings.py` for the switch on `EMBEDDING_PROVIDER`).
- Never hardcode secrets or vendor URLs inside services; pull them from config and pass them through function arguments.
- When invoking LangChain prompts, supply both `messages` and contextual kwargs for consistent behavior.
- Gate debug prints (`print("DEBUG: Retrieved docs")`) behind flags before productionizing.

### WAHA Integration
- Always attach `X-Api-Key` from `settings.WAHA_API_KEY` when hitting WAHA endpoints.
- Fetch current WAHA session configs before PATCH/PUT to avoid racey updates.
- Catch `requests.exceptions.RequestException` separately to differentiate connectivity issues from HTTP-level errors.

### Documentation & Comments
- Keep docstrings descriptive but concise; include parameter and return expectations even for helpers.
- Use inline comments sparingly and only for explaining why a non-obvious decision exists (not what the code is doing).
- When writing new helpers, include a short module-level docstring that links to the relevant service or router.

## Service Management & Observability
- Use `docker compose logs -f api` to tail the API service; drop into `docker compose exec api sh` when you need to inspect live files.
- Monitor WAHA threads through the dashboard and `docker compose logs --tail 200 api`; restart the service if new env vars arrive.
- When you bump dependencies, rerun `pip install -r requirements.txt` inside the venv and rebuild the docker image to keep lockfiles in sync.
- Keep this AGENTS file updated with any new commands, scripts, or expectations so future agents can hit the ground running.

## Troubleshooting & Diagnostics
- If ingestion fails, inspect `python -m uvicorn src.main:app --reload` logs for stack traces before rerunning `/api/debug/ingest`.
- Watch WAHA webhooks with `docker compose logs --tail 200 api` to see event validation failures or rate limits.
- Use `docker compose exec api sh` to open a shell inside the API container when you need to inspect generated data or run scripts.
- When Postgres schema drift shows up, `docker compose down -v && docker compose up --build` rebuilds the vector store and resets tables.
- Keep a list of recurring failures (e.g., `requests.exceptions.RequestException`) in `guides/` so future agents can quickly spot root causes.
- Validate `settings` values via `python - <<'PY'` quick scripts to ensure env vars are parsed the same way in production.

## Operational & Next-Step Notes
- Ingestion watches `docs/*.txt`; add new files then restart the API or hit `/api/debug/ingest` to refresh vectors.
- The vector collection name is `whatsapp_rag`; metadata flows through JSONB and is configured in `settings.POSTGRES_CONNECTION_STRING`.
- LangGraph persistence uses a `postgres_pool.ConnectionPool` capped at `max_size=20` to guard concurrency.
- Schedule `docker compose logs -f api` (docker) or `python -m pytest tests` (tests) after significant changes to verify behavior.
- Keep this AGENTS file synced with infra or workflow updates so future agents have a single source of truth.
- Keep a log of recurring issues (`guides/troubleshooting.md`) so new agents can reduce the learning curve.

## Cursor / Copilot Rules
- No `.cursor/rules/` or `.cursorrules` directory is present so no Cursor guardrails apply yet; update this section if they appear.
- No `.github/copilot-instructions.md` exists either; revisit whenever Copilot guidance is introduced.

## Recommended Next Steps for Agents
- After you finish a change, rerun the relevant service logs or tests described above before calling it done.
- When you add infrastructure or commands, document them in `guides/` in addition to updating this AGENTS.md.
- Keep doc additions simple (UTF-8 plain text) and cover a single topic; ingestion splits aggressively.
- Share secret-managing tips via secure channels, and delete temporary credential files when they are no longer needed.
- Confirm Postgres schema changes in `docker/init.sql` and adjust vector indexes or pricing data as necessary.
