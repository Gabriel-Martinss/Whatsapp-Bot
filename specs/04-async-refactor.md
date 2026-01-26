# Spec 4: Async Refactor Readiness

## 4.1 Purpose and Scope
Modernize `src/api/webhook.py` and `src/services/history.py` to use `asyncio`. This reduces thread overhead and prepares the app for high-concurrency workloads.

## 4.2 Functional Requirements
1.  **Async Routes**: Webhook endpoint defined as `async def`.
2.  **Non-blocking**: Database I/O and HTTP requests must not block the event loop.
3.  **Concurrency**: Use `FastAPI.BackgroundTasks` instead of `threading.Thread`.

## 4.3 Risks and Fallback Plans
*   **Risk**: `langchain-postgres` (PGVector) methods might be synchronous-only in the currently installed version.
*   **Mitigation**: Check `langchain-postgres` documentation/source.
*   **Fallback**: If async support is missing/unstable, wrap vector store calls in `loop.run_in_executor(None, func)`. This maintains the `async def` API surface while offloading valid blocking work.

## 4.4 Interfaces/Dependencies
*   **Database**: `psycopg[binary]>=3.1` (Required for `AsyncConnection`).
*   **HTTP**: `httpx` (Standard async http client).

## 4.5 Implementation Approach
1.  **Dependency Upgrade**: Ensure `psycopg` is version 3.x.
2.  **Database Layer (`src/services/history.py`)**:
    *   Switch `psycopg.connect` to `await psycopg.AsyncConnection.connect`.
    *   Use `async with conn:` context managers.
3.  **Webhook Layer (`src/api/webhook.py`)**:
    *   `async def webhook(..., background_tasks: BackgroundTasks)`.
    *   `background_tasks.add_task(process_message, ...)` (Make `process_message` async).
4.  **RAG Layer**:
    *   Audit `PGVector.similarity_search`.
    *   Apply `run_in_executor` wrapper if necessary.

## 4.6 Acceptance Criteria & Verification
*   [ ] **Syntax Check**: `ast` parsing confirms `process_message` is `async def` and uses `await`.
*   [ ] **Behavior Verification**: 
    1.  Add `await asyncio.sleep(1)` in the webhook handler.
    2.  Send 5 concurrent requests.
    3.  Total time should be ~1s (parallel), not 5s (serial).
*   [ ] **Fallback Trigger**: If RAG is sync, verify `run_in_executor` is used via code inspection.
