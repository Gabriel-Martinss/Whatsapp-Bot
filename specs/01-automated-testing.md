# Spec 1: Automated Testing Framework

## 1.1 Purpose and Scope
Establish a robust automated testing foundation to ensure code reliability and execution determinism. The scope includes setting up the `pytest` runner, creating reusable fixtures for external dependencies (Postgres, WAHA), and ensuring high test coverage for critical paths.

## 1.2 Functional Requirements
1.  **Test Runner**: Execute tests via `pytest` with `pytest-asyncio` for async support.
2.  **Coverage Targets**:
    *   **Total Project**: >80%
    *   `src/services/rag.py`: >90% (Mocked vector store interactions)
    *   `src/services/history.py`: >90% (Mocked DB interactions)
    *   `src/api/webhook.py`: >80% (Happy path + Error conditions)
3.  **Isolation**: Tests must use `unittest.mock` or `pytest-mock` to avoid any network requests to real WAHA instances or live database connections.

## 1.3 Non-functional Requirements
*   **Performance**: The entire local test suite must complete in under 5 seconds (excluding docker integration tests).
*   **Determinism**: Tests must pass consistently regardless of execution order (`pytest-randomly` can verify this later).
*   **Maintainability**: Fixtures must be defined in `tests/conftest.py` with appropriate scopes (`session` for immutable configs, `function` for mocks).

## 1.4 Interfaces/Dependencies
*   **Libraries**:
    *   `pytest>=8.0`
    *   `pytest-asyncio>=0.23`
    *   `pytest-cov>=4.1`
    *   `httpx` (for `TestClient`)
*   **Mocks**:
    *   `AsyncMock` (from `unittest.mock`) for mimicking `psycopg.AsyncConnection`.

## 1.5 Implementation Approach
1.  **Configuration (`pyproject.toml`)**:
    ```toml
    [tool.pytest.ini_options]
    asyncio_mode = "auto"
    testpaths = ["tests"]
    addopts = "--cov=src --cov-report=term-missing"
    ```
2.  **Fixtures (`tests/conftest.py`)**:
    *   `mock_db_pool` (scope='function'): Patches `psycopg_pool.AsyncConnectionPool` to yield a mock connection/cursor. Must verify `await` calls.
    *   `mock_waha_client` (scope='function'): Patches `httpx.AsyncClient` used in `src/services/waha.py`.
    *   `settings_override` (scope='session'): Sets `TESTING=True` and dummy API keys.
3.  **Test Strategy**:
    *   **Unit**: Mock everything. Verify logic flow.
    *   **Async**: Ensure async functions are awaited. Use `await` in tests.

## 1.6 Acceptance Criteria & Verification
*   [ ] **Execution**: `pytest` completes without errors/warnings.
*   [ ] **Coverage**: `pytest --cov` output confirms >80% coverage for target files.
*   [ ] **Async Correctness**: Tests for `history.py` fail if `await` is removed from DB calls (verified by mutation or code review).
*   [ ] **Validation**: Inspect `tests/conftest.py` to ensure no live sockets are opened.
