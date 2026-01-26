# System Documentation

**Root Context for WhatsApp Bot System**

This folder contains the authoritative documentation for the WhatsApp RAG Chatbot. It is designed to be the single source of truth for both human engineers and AI assistants.

## Documentation Index

| File | Purpose |
| :--- | :--- |
| **[00-index.md](./00-index.md)** | This file. Principles and root navigation. |
| **[01-architecture.md](./01-architecture.md)** | System overview, components, and data flow. |
| **[02-standards.md](./02-standards.md)** | Coding conventions, project structure, and patterns. |
| **[03-linting.md](./03-linting.md)** | Tooling expectations, Ruff rules, and enforcement. |
| **[04-ai-rules.md](./04-ai-rules.md)** | operational guidelines for AI assistants modifying this system. |

## Documentation-as-Context Principles

1.  **Living Documents**: These guides are not historical records; they are current context. If code changes, these documents MUST be updated in the same pull request/commit.
2.  **Explicit over Implicit**: Do not assume knowledge. If a convention exists (e.g., "always use snake_case"), write it down.
3.  **Machine Readable**: Use lists, tables, and clear headers to ensure LLMs and scripts can parse the structure easily.
4.  **No Duplication**: If a concept is defined in `02-standards.md`, do not redefine it in `03-linting.md`. Link to it.

## For AI Assistants

When you are asked to "understand the system" or "fix a bug", you **MUST** read these guides first.
-   Start here (`00-index.md`) to get your bearings.
-   Check `01-architecture.md` to map the components.
-   Verify your proposed code against `02-standards.md` and `03-linting.md`.
-   Adhere to behavioral constraints in `04-ai-rules.md`.
