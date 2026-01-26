# AI Operational Rules

**Guidelines for AI Assistants working on this codebase.**

## 1. Primary Directives

1.  **Do No Harm**: existing features must not break. If you are unsure about a dependency, ASK.
2.  **Follow the Style**: Match the existing coding style (see `02-standards.md`) and linting rules (see `03-linting.md`).
3.  **Update Documentation**: If you add a new feature or change an architecture component, you **MUST** update the relevant `guides/` file. Content drift is failure.

## 2. Interpretation Rules

-   **Canonical Source**: The `src/` directory is the ground truth for behavior. `guides/` is the ground truth for *intent*.
-   **Config Handling**: Assume `src/core/config.py` is the only way to read environment variables. Do not introduce `os.getenv` calls in business logic.
-   **Persistence**: Assume `pgvector` and `psycopg` are the only persistence layers. Do not introduce SQLite or other DBs without explicit user approval.

## 3. Interaction Protocols

-   **Before Coding**: Briefly state your plan. Confirm the user wants the change.
-   **After Coding**: Verify linting (`ruff check`).
-   **On Error**: specificy exactly which file and line caused the error. Do not fix blindly; read the code first.

## 4. Forbidden Assumptions

-   **DO NOT Assume** that `docker compose` is running. The user might be running `uvicorn` locally.
-   **DO NOT Assume** that `docs/` contains files. It might be empty.
-   **DO NOT Assume** you can delete `requirements.txt`.
