# backend/routes/

## Purpose
HTTP endpoints and the live call stream.

## Contents
- `__init__.py`: package marker.
- `upload.py`: accepts a PDF with patient details and a follow-up time, then stores everything.
  The dashboard uses the older path `/upload/consultation`.
- `twilio_webhook.py`: `/twilio/twiml` tells Twilio to open a stream. `/twilio/stream/{id}` runs
  the call, then triages it, saves the log and alerts the doctor.
- `followups.py`: `/doctor/*`: patients, consultations and call logs for the dashboard, and status
  changes.
- `patient_routes.py`: create and read a patient.

## How it fits in
`frontend/src/app/page.tsx` calls `followups.py` and `upload.py`. Twilio calls
`twilio_webhook.py`.

## Gotchas
- None of these check who is calling. See `THREATS.md`.
- The work after a call is in the `finally` block of the WebSocket handler, so it also runs when
  the connection drops.
