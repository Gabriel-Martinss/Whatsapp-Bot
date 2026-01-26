# Coding Standards

**Development Conventions & Style Guide**

## 1. Project Organization

### Module Layout (`src/`)
-   **`src/api/`**: FastAPI routers and validtors. Web-facing code only.
-   **`src/services/`**: Business logic, database wrappers, and external API clients (WAHA, OpenAI).
-   **`src/agents/`**: LangGraph definitions, nodes, and state management.
-   **`src/core/`**: Configuration (`config.py`) and global utilities.

### Root Files
-   **`docker/`**: Infrastructure configuration.
-   **`docs/`**: Knowledge base text files (Ingested by RAG).

## 2. Python Conventions

### Style
-   **Formatter**: We use `ruff format` (compatible with Black).
-   **Line Length**: 88 characters.
-   **Indentation**: 4 spaces.

### Naming
-   **Modules/Variables/Functions**: `snake_case` (e.g., `process_webhook`, `chat_id`).
-   **Classes**: `PascalCase` (e.g., `WahaClient`, `AgentState`).
-   **Constants**: `UPPER_SNAKE_CASE` (e.g., `DEFAULT_MODEL`).
-   **Private Members**: Prefix with `_` (e.g., `_internal_helper`).

### Typing
-   **Explicit Typing**: All public functions MUST have type hints.
-   **Return Types**: Always specify return types, even for `None`.
    ```python
    def get_token(user_id: str) -> str | None:
        ...
    ```
-   **Modern Syntax**: Use `|` for Union (Python 3.10+).

## 3. Best Practices

### Configuration
-   **No Hardcoding**: Never hardcode secrets or URLs. Use `src.core.config.settings`.
-   **Environment Variables**: Define new config in `.env` and map it in `src/core/config.py`.

### Error Handling
-   **Fail Gracefully**: Webhooks must return 200 OK to WhatsApp even if processing fails (to avoid retry loops), but should log the error.
-   **Catch Specifics**: Avoid bare `except:` clauses. Catch `ValueError`, `KeyError`, etc.

### Logging
-   **Structured**: Currently using `print()` for simple feedback in docker logs.
-   **Context**: Log messages should include `chat_id` where applicable to trace conversation flows.

## 4. Testing
-   **Framework**: `pytest`.
-   **Location**: `tests/` directory.
-   **Naming**: Test files must start with `test_`.
