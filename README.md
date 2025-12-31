# WhatsApp Chatbot (FastAPI + WAHA)

This project is a WhatsApp Chatbot bootstrapped with **FastAPI** (Python) and **WAHA** (WhatsApp HTTP API), running in Docker.

It is designed to be easily extensible to use the OpenAI API for intelligent responses.

## Architecture

*   **API Service** (Python/FastAPI): Handles the business logic, receives webhooks, and sends commands.
*   **WAHA Service** (Docker): Runs a headless WhatsApp instance (using `whatsapp-web.js`) and exposes an HTTP API.
*   **Docker Compose**: Orchestrates both services and networking.

## Features

*   **FastAPI**: Modern, high-performance web framework.
*   **Hot Reloading**: Edit `app.py` locally and changes apply instantly.
*   **Auto-Configuration**: The API automatically configures the WAHA webhook on startup.
*   **Robust Auth**: Fixed credentials and automatic session recovery.

## Prerequisites

*   Docker & Docker Compose installed.

## Setup & Run

1.  **Clone the repository.**
2.  **Create `.env` file** (if not already present, see Configuration).
3.  **Start the services:**
    ```bash
    docker-compose up -d --build
    ```
4.  **Connect WhatsApp:**
    *   Open [http://localhost:3000](http://localhost:3000)
    *   Log in with `admin` / `admin`.
    *   Scan the QR Code with your WhatsApp app.

Once scanned, any message sent to the WhatsApp number will trigger the bot in `app.py`.

## Configuration

The project uses a `.env` file for secrets.

```env
# WAHA Authentication
WAHA_API_KEY=xyz123supersecret
WAHA_DASHBOARD_USERNAME=admin
WAHA_DASHBOARD_PASSWORD=admin
WHATSAPP_SWAGGER_USERNAME=admin
WHATSAPP_SWAGGER_PASSWORD=admin
```

These variables are automatically passed to the containers via `docker-compose.yml`.

## Development

*   **`app.py`**: Main application entry point. Modifying this file will auto-reload the server.
*   **`services/waha.py`**: Wrapper class for interacting with the WAHA API.

### Logs
To see the bot in action and debug:
```bash
docker-compose logs -f api
```

## Future Roadmap

*   Integration with OpenAI API for intelligent responses.
*   Handling of different media types (images, audio).
*   Context-aware conversations.
