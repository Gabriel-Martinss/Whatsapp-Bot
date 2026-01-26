# Spec 3: Structured Logging and Telemetry

## 3.1 Purpose and Scope
Replace ad-hoc `print()` statements with structured JSON logging to facilitate log aggregation (e.g., Datadog, CloudWatch, ELK) and debugging.

## 3.2 Functional Requirements
1.  **Format**: Logs must be output as single-line JSON objects.
2.  **Schema**:
    *   `timestamp`: ISO8601 string (UTC).
    *   `level`: Severity (INFO, ERROR, WARN, DEBUG).
    *   `message`: Human-readable text.
    *   `module`: Python module name.
    *   `chat_id`: (Optional) Contextual ID for tracing.
    *   `trace_id`: (Optional) Request ID (if middleware added later).
    *   `exc_info`: Stack trace (only for ERROR/CRITICAL).
3.  **Stream**: Output to `stdout` (Container standard).

## 3.3 Implementation Approach
### Decision: Standard `logging` vs `structlog`
*   **Choice**: Standard `logging` library with a generic JSON Formatter.
*   **Justification**: `structlog` adds a dependency and learning curve. For this project's scale, a simple `logging.Formatter` subclass is sufficient and keeps `requirements.txt` lean.

### Details
1.  **Helper (`src/core/logging.py`)**:
    *   Class `JSONFormatter(logging.Formatter)`: Overrides `format` to dump a dict.
    *   Function `setup_logging()`: Configures root logger.
2.  **Usage**:
    ```python
    import logging
    logger = logging.getLogger(__name__)
    logger.info("Processing message", extra={"chat_id": "123"})
    ```
3.  **Refactor**:
    *   Replace `print(f"Error: {e}")` with `logger.error("Error...", exc_info=True)`.

## 3.4 Acceptance Criteria & Verification
*   [ ] **Schema Validation**: Run the app, grep logs, and pipe to `jq` to verify structure.
    *   Command: `docker compose logs api | head -n 1 | jq .`
*   [ ] **Traceability**: Simulate an error; verify `exc_info` field contains a stack trace string.
*   [ ] **Cleanliness**: `grep -r "print(" src/` returns no results (except meant-for-cli scripts).
