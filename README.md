# AuraHealth - AI Patient Follow-Up Agent

An AI-powered healthcare assistant that automatically performs post-consultation follow-ups with patients via phone calls. The system schedules follow-ups after a doctor visit, calls patients using an AI voice agent powered by Gemini, collects health updates through real-time conversation, triages urgency, and escalates concerns to doctors when necessary.

---

## Problem

After consultations, doctors prescribe treatment but often lose track of patient progress. Patients must book another appointment for simple follow-ups, leading to:

* Delayed care
* Overloaded clinics
* Poor treatment adherence
* Missed complications

This project automates follow-up care using an AI agent that contacts patients at scheduled intervals.

---

## Solution

Doctors upload consultation PDFs and define a follow-up schedule (relative days or an exact date/time). An AI agent automatically calls the patient, conducts a structured health check using RAG-augmented context from the original consultation, and summarizes outcomes. High-urgency cases trigger an SMS alert to the doctor.

### Workflow

1. Doctor uploads consultation PDF via the dashboard
2. PDF is parsed, chunked, embedded, and stored in Pinecone for RAG retrieval
3. Doctor selects a follow-up schedule (e.g., 7 days or a specific date/time)
4. A scheduler (Render cron job) periodically triggers the backend to check for due follow-ups
5. AI initiates an outbound call to the patient via Twilio
6. Real-time bidirectional audio streams over WebSocket (Twilio <-> Backend)
7. Google STT transcribes patient speech; Gemini generates contextual responses; Google TTS synthesizes replies
8. After the call, a triage analysis classifies urgency (low / medium / high)
9. If high urgency, the doctor is notified via SMS and the case is flagged on the dashboard

---

## System Architecture

```
Doctor Dashboard (Next.js)
        |
        v
   FastAPI Backend
        |
 +------+-----------------------+
 |      |                       |
 v      v                       v
Database Scheduler (cron)        AI Agent (Gemini 2.5 Flash)
(Supabase) (/trigger-followups)  + RAG (Pinecone)
        |                       |
        v                       v
     Twilio <-> Google STT / Google TTS
          (Bidirectional WebSocket Media Stream)
```

---

## Tech Stack

### Backend

* **FastAPI** - API server, webhooks, & WebSocket streaming
* **Python 3.11+**
* **SQLAlchemy 2.0** + **pg8000 / psycopg** - ORM + PostgreSQL drivers (SQLite fallback for local dev)
* **Pydantic + pydantic-settings** - validation & config
* **Uvicorn** - ASGI server

### AI & Voice

* **LLM:** Google Gemini via **Vertex AI** (`gemini-2.5-flash`)
* **Speech-to-Text:** **Google Cloud Speech-to-Text** (phone_call model, enhanced, MULAW 8kHz)
* **Text-to-Speech:** **Google Cloud Text-to-Speech** (en-US-Journey-F voice, MULAW 8kHz)
* **Vector Search (RAG):** **Pinecone** (`text-embedding-004`, 768-dim, cosine similarity)
* **Document Storage:** **Google Cloud Storage**
* **PDF Parsing:** **pdfplumber**
* **Conversation Orchestration:** Custom AI agent with system prompts & triage logic

### Telephony

* **Twilio Programmable Voice**
  * Outbound calls with TwiML
  * Bidirectional WebSocket media streaming
  * Call lifecycle events
* **Twilio SMS** - doctor escalation alerts

### Database

* **PostgreSQL on Supabase** (via the Supavisor session pooler)
* **SQLite** fallback for local development

### Frontend (Doctor Dashboard)

* **Next.js 16** with App Router
* **React 19**
* **TypeScript**
* **Tailwind CSS v4**
* **Framer Motion** for animations
* **Lucide React** icons

### Hosting

* Backend: **Render** web service (single instance for WebSocket session stability) + Render cron job for the follow-up scheduler
* Database: **Supabase** (PostgreSQL)
* Frontend: **Next.js on Vercel**
* Google Cloud services (still used): **Vertex AI, Cloud Speech, Cloud TTS, Cloud Storage**
* Local tunneling: **ngrok** for Twilio webhook access during development

---

## Project Structure

```
cheeseHacks26/
|
|-- backend/
|   |-- main.py                    # FastAPI app, CORS, router includes, DB init on startup
|   |-- config/
|   |   |-- settings.py            # Environment variables & configuration
|   |   `-- database.py            # SQLAlchemy engine & session setup
|   |
|   |-- models/
|   |   |-- patient.py             # Patient ORM model
|   |   |-- consultation.py        # Consultation ORM model
|   |   `-- call_log.py            # CallLog ORM model
|   |
|   |-- routes/
|   |   |-- followups.py           # Follow-up trigger & doctor dashboard endpoints
|   |   |-- patient_routes.py      # Patient CRUD endpoints
|   |   |-- twilio_webhook.py      # TwiML generation & WebSocket media stream handler
|   |   `-- upload.py              # PDF upload, parsing, embedding & scheduling
|   |
|   |-- services/
|   |   |-- gemini_service.py      # AI orchestration (Vertex AI + STT + TTS + RAG)
|   |   |-- speech_to_text.py      # Google Cloud STT async streaming
|   |   |-- text_to_speech.py      # Google Cloud TTS synthesis
|   |   |-- call_service.py        # Twilio outbound call initiation
|   |   |-- session_state.py       # In-memory session store for active calls
|   |   |-- escalation_service.py  # Doctor notification via Twilio SMS
|   |   |-- embedding_service.py   # Vertex AI text embedding generation
|   |   |-- pinecone_service.py    # Pinecone vector DB operations
|   |   |-- gcs_service.py         # Google Cloud Storage upload
|   |   |-- pdf_parser.py          # PDF text extraction via pdfplumber
|   |   `-- scheduler.py           # Scheduler trigger router
|   |
|   |-- agents/
|   |   |-- prompts.py             # System prompt & triage analysis prompt templates
|   |   `-- triage_logic.py        # TriageAnalyzer - post-call urgency classification
|   |
|   `-- utils/
|       |-- helpers.py             # JSON extraction, phone normalization, text chunking
|       `-- logger.py              # Logging configuration
|
|-- frontend/
|   |-- src/app/
|   |   |-- page.tsx               # Doctor dashboard (Dashboard, Upload, Call Logs tabs)
|   |   |-- layout.tsx             # Root layout
|   |   `-- globals.css            # Global styles
|   |-- .env.example               # NEXT_PUBLIC_API_URL template
|   |-- package.json
|   `-- next.config.ts
|
|-- requirements.txt               # Python dependencies
|-- startup.sh / startup.bat       # Start backend & frontend together (macOS/Linux / Windows)
|-- render.yaml                    # Render Blueprint: backend web service + follow-up cron job
|-- .env.example                   # Backend environment variable template
|-- Dockerfile                     # Docker build for the backend
|-- test.py                        # Database connection test
`-- test_workflow.py               # End-to-end workflow test
```

---

## Database Schema

### Patients

| Column       | Type              | Notes            |
|--------------|-------------------|------------------|
| id           | UUID (PK)         | Auto-generated   |
| name         | String            |                  |
| phone_number | String (unique)   | E.164 format     |
| doctor_id    | String            |                  |
| created_at   | DateTime (tz)     |                  |

### Consultations

| Column          | Type           | Notes                                      |
|-----------------|----------------|---------------------------------------------|
| id              | UUID (PK)      | Auto-generated                              |
| patient_id      | UUID (FK)      | References patients.id                      |
| doctor_id       | String         |                                             |
| pdf_url         | String         | GCS URL to uploaded consultation PDF        |
| summary_text    | String         | Extracted text from PDF                     |
| follow_up_date  | DateTime (tz)  | Scheduled call time                         |
| status          | String         | `pending` / `calling` / `completed` / `escalated` |
| created_at      | DateTime (tz)  |                                             |

### Call Logs

| Column          | Type           | Notes                                    |
|-----------------|----------------|------------------------------------------|
| id              | UUID (PK)      | Auto-generated                           |
| conversation_id | String (idx)   | Links to session state                   |
| consultation_id | UUID (FK)      | References consultations.id              |
| transcript      | String         | Full call conversation                   |
| ai_summary      | String         | AI-generated clinical summary            |
| urgency_level   | String         | `low` / `medium` / `high`               |
| call_duration   | Integer        | Seconds                                  |
| call_status     | String         | `started` / `completed` / `failed`       |
| dashboard_alert | Boolean        | Flag for doctor dashboard visibility     |
| created_at      | DateTime (tz)  |                                          |

---

## AI Agent Design

The AI agent acts as **Emily**, a warm and professional nurse practitioner who conducts structured medical follow-ups over the phone.

### Responsibilities

* Greet the patient by name and verify they are available to talk
* Ask about symptoms and health changes since the last visit
* Check medication adherence and side effects
* Detect worsening conditions or new concerns
* Keep responses to 1-3 short sentences, ending with a clear question
* Never provide medical diagnosis; direct emergencies to ER / 911
* Close with a structured goodbye when the conversation is complete

### RAG Context

Before each call, the agent retrieves relevant chunks from the patient's consultation PDF via Pinecone vector search. This provides context about the original diagnosis, prescribed medications, and treatment plan.

### Post-Call Triage

After the call ends, the full transcript is analyzed by Gemini using a triage prompt:

```json
{
  "summary": "Patient reports reduced pain but mild nausea from medication.",
  "urgency": "medium",
  "requires_doctor": true
}
```

**Urgency Levels:**

| Level  | Criteria                                                        | Action                          |
|--------|-----------------------------------------------------------------|---------------------------------|
| Low    | Improving/stable, minor or no side effects                      | Marked completed                |
| Medium | Moderate side effects, slow progress, mild new symptoms         | Flagged on dashboard            |
| High   | Severe pain, worsening, critical non-adherence, patient requests doctor | SMS sent to doctor, escalated   |

---

## API Endpoints

### Doctor Dashboard

| Method | Path                                   | Purpose                        |
|--------|----------------------------------------|--------------------------------|
| GET    | `/doctor/patients`                     | List all patients              |
| GET    | `/doctor/consultations`                | List all consultations         |
| GET    | `/doctor/call-logs`                    | List call logs (newest first)  |
| PUT    | `/doctor/consultations/{id}/status`    | Update consultation status     |

### Patient Management

| Method | Path                   | Purpose              |
|--------|------------------------|----------------------|
| POST   | `/patients/`           | Create new patient   |
| GET    | `/patients/{id}`       | Get patient by UUID  |

### Upload & Scheduling

| Method | Path                      | Purpose                                                |
|--------|---------------------------|--------------------------------------------------------|
| POST   | `/upload-consultation`    | Upload PDF, parse, embed, and schedule follow-up       |
| POST   | `/upload/consultation`    | Alias endpoint                                         |

Accepts form data: `patient_name`, `phone_number`, `followup_days` (relative) or `followup_datetime` (absolute ISO-8601), `file` (PDF), `doctor_id`

### Twilio Webhooks

| Method | Path                                | Purpose                                      |
|--------|-------------------------------------|----------------------------------------------|
| POST   | `/twilio/twiml`                     | Returns TwiML to connect call to WebSocket   |
| WS     | `/twilio/stream/{consultation_id}`  | Bidirectional audio media stream              |

### Scheduler Triggers

| Method | Path                       | Purpose                           |
|--------|----------------------------|-----------------------------------|
| GET    | `/trigger-followups`       | Check & initiate due follow-ups   |
| POST   | `/cron/trigger-followups`  | Alias for the scheduler             |

### Health Check

| Method | Path  |
|--------|-------|
| GET    | `/`   |

---

## Call Flow (Detailed)

1. The scheduler (Render cron) hits `/trigger-followups`
2. Backend queries consultations where `status = 'pending'` and `follow_up_date <= NOW()`
3. For each due consultation, status is set to `calling` and Twilio outbound call is initiated
4. Twilio requests TwiML from `/twilio/twiml?consultation_id=...`
5. TwiML instructs Twilio to open a WebSocket media stream to `/twilio/stream/{consultation_id}`
6. **GeminiService** initializes:
   * Loads patient context (name, consultation summary) from database
   * Queries Pinecone for relevant consultation chunks (RAG)
   * Initializes Vertex AI chat with system prompt + RAG context
   * Starts Google STT async streaming
7. AI generates a greeting and streams synthesized audio back to Twilio
8. **Real-time loop:**
   * Twilio sends patient audio (MULAW base64) over WebSocket
   * Audio is fed to Google STT for streaming transcription
   * When a final transcript is received, it's sent to Gemini
   * Gemini's response is synthesized via Google TTS
   * TTS audio chunks are streamed back to Twilio
9. When the AI detects the conversation is complete, it says goodbye and closes the stream
10. **Post-call processing:**
    * Full transcript is passed to TriageAnalyzer
    * Urgency and summary are extracted via Gemini
    * CallLog is created/updated in the database
    * Consultation status is updated (`completed` or `escalated`)
    * If high urgency, doctor receives SMS via Twilio

---

## Doctor Dashboard (Frontend)

The dashboard is a dark-themed, responsive single-page application with three tabs:

### Dashboard Tab
* Lists all active consultations with status badges (Pending / Completed / Escalated)
* Shows patient name, follow-up date, and consultation summary
* "Resolve" button for escalated cases to mark them as addressed

### Upload Tab
* Form to schedule a new follow-up call
* Select a patient from the existing roster
* Pick a follow-up date and time (must be in the future)
* Upload the consultation PDF
* Submits to the backend for processing, embedding, and scheduling

### Call Logs Tab
* Grid view of completed phone calls
* Displays AI-generated summary, transcript preview, call duration, and status
* Color-coded urgency indicators (green = low, amber = medium, red = high)

---

## Session Management

Active call sessions are tracked via an in-memory `SessionStateStore`:

* Maps `conversation_id` to `consultation_id`, `stream_sid`, transcript, and timestamps
* Deduplicates Twilio media events by event ID
* Auto-cleans on call completion

**Note:** Run the backend as a single instance (one Render service, no horizontal scaling) to avoid cross-instance session loss during live calls.

---

## Safety Considerations

* AI never provides medical diagnosis
* Always advises contacting a doctor or calling 911 for emergencies
* Secure storage of patient data in Supabase Postgres (RLS enabled) and GCS
* HTTPS required for all external communication
* Minimal PHI storage for demo purposes

---

## Local Setup

### 1. Clone Repo

```bash
git clone <repo-url>
cd cheeseHacks26
```

### 2. Create Python Environment

```bash
python -m venv venv
source venv/bin/activate
```

### 3. Install Dependencies

```bash
# Backend
pip install -r requirements.txt

# Frontend
cd frontend && npm install && cd ..
```

### 4. Environment Variables

Create a `.env` file in the project root:

```
DATABASE_URL=postgresql://postgres.<project-ref>:<url-encoded-password>@aws-0-<region>.pooler.supabase.com:5432/postgres   # or sqlite:///./test.db for local
TWILIO_ACCOUNT_SID=
TWILIO_AUTH_TOKEN=
TWILIO_PHONE_NUMBER=
DOCTOR_ALERT_PHONE_NUMBER=
HOST_DOMAIN=your-ngrok-domain.ngrok-free.dev
GOOGLE_PROJECT_ID=
GCP_LOCATION=us-central1
GOOGLE_APPLICATION_CREDENTIALS=path/to/service-account.json
VERTEX_AI_MODEL=gemini-2.5-flash
PINECONE_API_KEY=
PINECONE_ENV=us-east-1
CORS_ORIGINS=*   # comma-separated frontend origins in production, e.g. https://my-app.vercel.app
```

See [.env.example](.env.example) for the full list. The frontend reads `NEXT_PUBLIC_API_URL` (see [frontend/.env.example](frontend/.env.example)); it is only needed when the backend is not on `localhost:8000`.

### 5. Set Up ngrok (for Twilio webhooks)

```bash
ngrok http 8000 --domain=your-ngrok-domain.ngrok-free.dev
```

### 6. Run Services

**Option A: Start both together**

```bash
chmod +x startup.sh
./startup.sh      # macOS/Linux
startup.bat       # Windows
```

**Option B: Start separately**

```bash
# Terminal 1: Backend (must run from inside backend/: the code imports as `config.*`, `routes.*`, ...)
cd backend && uvicorn main:app --reload

# Terminal 2: Frontend
cd frontend && npm run dev
```

* Backend: http://localhost:8000
* Frontend: http://localhost:3000

---

## Docker

```bash
docker build -t patient-followup .
docker run -p 8000:8000 --env-file .env patient-followup
```

The container listens on `$PORT` (default 8000), which Render injects automatically.

Run a single instance in production: live call state is held in memory.

---

## Features

* Doctor dashboard with consultation management, upload, and call log views
* PDF upload with automatic text extraction and vector embedding
* RAG-augmented AI conversations using Pinecone vector search
* Automated follow-up scheduling (relative days or absolute date/time)
* Real-time AI phone calls via Twilio WebSocket streaming
* Bidirectional audio: Google STT (transcription) + Gemini (reasoning) + Google TTS (synthesis)
* Post-call triage analysis with urgency classification
* Doctor escalation alerts via SMS for high-urgency cases
* In-memory session management for active call tracking

---

## Future Improvements

* Multilingual patient calls
* Emotion detection in patient speech
* EHR integration
* SMS fallback when calls fail
* Nurse dashboard
* HIPAA-compliant deployment
* Queue-based scheduling (Cloud Tasks) for higher scale and retries

---

## Hackathon Value Proposition

* Reduces unnecessary follow-up appointments
* Improves patient outcomes through proactive monitoring
* Saves doctor time with AI-powered triage
* Enables scalable, automated healthcare follow-ups

---

## License

MIT License

---

## Contributors

Hackathon Team - AuraHealth

---

## Deployment (Supabase DB + Render backend + Vercel frontend)

### 1. Database on Supabase
1. Create a Supabase project (pick a region close to your Render region).
2. **Connect → Session pooler** → copy the connection string (port 5432) and put your database password in it, URL-encoded. Use the pooler URL, not the direct `db.<ref>.supabase.co` host: Render is IPv4-only and the direct host is IPv6-only.
3. No manual schema setup: the backend creates the tables in a FastAPI startup hook (not at import time) and enables Row Level Security on them, so the Supabase public REST API cannot read patient data. The backend connects as `postgres`, which bypasses RLS. If the database is unreachable at boot, the error is logged (`DB init failed: ...`) and the server still starts, so check the Render logs if requests fail with DB errors. Connections use `pool_pre_ping` so stale pooled connections are replaced automatically.
4. If you use the transaction pooler (port 6543) instead, that is also handled automatically (prepared statements are disabled).

### 2. Backend on Render
1. Push the repo to GitHub, then in Render: **New → Blueprint** and pick the repo. [render.yaml](render.yaml) creates the FastAPI web service and a cron job that hits `/trigger-followups` every 15 minutes (replaces Google Cloud Scheduler).
2. Fill in the secret env vars Render prompts for (see [.env.example](.env.example)): `DATABASE_URL` (the Supabase string), Twilio, Pinecone, `GOOGLE_PROJECT_ID`, and `CORS_ORIGINS` (your Vercel URL, e.g. `https://my-app.vercel.app`).
3. Add a **Secret File** named `service-account.json` with your Google service-account key (it is mounted at `/etc/secrets/service-account.json`).
4. Once live, set your Twilio webhooks / `HOST_DOMAIN` host to `<service>.onrender.com`. `HOST_DOMAIN` defaults to Render's hostname automatically.

### 3. Frontend on Vercel
1. **Add New Project** → import the repo → set **Root Directory** to `frontend`.
2. Add the env var `NEXT_PUBLIC_API_URL=https://<service>.onrender.com` (see [frontend/.env.example](frontend/.env.example)), then deploy.
3. Redeploy whenever `NEXT_PUBLIC_API_URL` changes (it is inlined at build time).
