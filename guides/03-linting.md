# Linting & Quality Tools

**We use [Ruff](https://docs.astral.sh/ruff/) for both linting and formatting.**

## 1. Configuration (`pyproject.toml`)

Our configuration is stored in `pyproject.toml` under `[tool.ruff]`.

### Key Settings
-   **Line Length**: 88
-   **Target Version**: Python 3.10+
-   **Enabled Rule Sets**:
    -   `E` (pycodestyle errors)
    -   `F` (Pyflakes)
    -   `I` (isort - Import sorting)
    -   `B` (flake8-bugbear - Common bugs)
    -   `E4`, `E7`, `E9` (Essential syntax/logic checks)

## 2. Rules & Expectations

### Import Sorting
Ruff automatically sorts and groups imports.
-   **Standard Library** first.
-   **Third Party** second.
-   **Local Application** last.
-   *Do not manually format imports; let the tool do it.*

### Unused Imports
Ruff will flag unused imports. Remove them.

### Common Issues to Avoid
-   **B008**: Do not perform function calls in argument defaults (e.g., `def foo(d=Body(...))`). Use `Annotated` instead:
    ```python
    def foo(d: Annotated[dict, Body(...)])
    ```
-   **Undefined Variables**: Ruff catches these immediately.

## 3. Commands

### Check Code (Read-Only)
```bash
ruff check .
```

### Auto-Fix Issues
```bash
ruff check --fix .
```
*Note: This will fix simple things like unused imports or standard library issues.*

### Format Code
```bash
ruff format .
```
*Note: This re-writes your code to match the Black style guide.*

## 4. CI/CD Enforcement
(Future) These commands are expected to pass (exit code 0) before any merge.
