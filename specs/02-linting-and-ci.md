# Spec 2: Linting and CI Enforcement

## 2.1 Purpose and Scope
Enforce code style and quality standards automatically via GitHub Actions to prevent technical debt. This spec defines the configuration for `ruff` and the CI workflow.

## 2.2 Functional Requirements
1.  **Linting**: Use `ruff` to enforce:
    *   **PEP 8** compliance.
    *   **Imports**: Sorted via `isort` rules (I).
    *   **Bugs**: Common pitfalls via `bugbear` (B).
2.  **Formatting**: Use `ruff format` to strictly enforce code style (replacing `black`).
3.  **CI Pipeline**: A GitHub Actions workflow that blocks PR merges on failure.

## 2.3 Non-functional Requirements
*   **Speed**: CI workflow should complete in under 2 minutes using dependency caching.
*   **Visibility**: Status badges must be visible in the README (optional but recommended).
*   **Feedback**: Failures must report the specific file and line number in the Action logs.

## 2.4 Assumptions and Constraints
*   **Provider**: GitHub Actions (Runner: `ubuntu-latest`).
*   **Python Version**: 3.10 and 3.11 (Matrix build).

## 2.5 Implementation Approach
1.  **Configuration (`pyproject.toml`)**:
    *   Target Python: 3.10
    *   Line Length: 88
    *   Select: `["E", "F", "B", "I", "W", "UP"]` (UP = pyupgrade)
2.  **Workflow File (`.github/workflows/ci.yml`)**:
    *   **Trigger**: `push` (branches: main), `pull_request` (branches: main).
    *   **Jobs**:
        ```yaml
        build:
          runs-on: ubuntu-latest
          steps:
            - uses: actions/checkout@v4
            - uses: actions/setup-python@v5
              with:
                python-version: "3.10"
                cache: 'pip' # Enable caching
            - run: pip install -r requirements.txt
            - run: ruff format --check .
            - run: ruff check .
            - run: pytest
        ```
3.  **Rollback/Contingency**:
    *   If `ruff` rules prove too strict during migration, specific codes will be ignored in `pyproject.toml` (e.g., `ignore = ["E501"]`) rather than disabling the tool.

## 2.6 Acceptance Criteria & Verification
*   [ ] **Local Run**: `ruff check .` returns 0 exit code.
*   [ ] **CI Matrix**: Workflow runs successfully for both Python 3.10 (and optionally 3.11).
*   [ ] **Performance**: CACHE HIT observed in CI logs on second run.
*   [ ] **Failure State**: Introduce a syntax error, push, and verify Action fails suitable.
