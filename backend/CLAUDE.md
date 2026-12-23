# backend/

## Purpose
FastAPI service: receives consultations, phones patients, talks to them live, and rates the call.

## Contents
- `__init__.py`: package marker.
- `main.py`: creates the app, sets CORS, mounts the routers, and creates the tables on startup.
- `config/`: settings from the environment, and the database engine.
- `models/`: the three tables: patients, consultations, call logs.
- `routes/`: HTTP endpoints and the Twilio audio WebSocket.
- `services/`: the call itself, plus clients for Twilio, Google Cloud and Pinecone.
- `agents/`: prompts for the caller, and the urgency triage after a call.
- `utils/`: parsing, phone number and logging helpers.

## How it fits in
Upload: `routes/upload.py` stores the PDF, its text and its vectors. Later `services/scheduler.py`
dials, Twilio opens the stream in `routes/twilio_webhook.py`, `services/gemini_service.py` runs
the conversation, and `agents/triage_logic.py` rates it.

## Gotchas
- Run it from inside this folder. Imports are `config.*`, not `backend.config.*`.
- There are no migrations. `create_all` adds missing tables but never changes existing ones.
