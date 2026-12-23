# backend/services/

## Purpose
Everything that talks to an outside service, plus call state and scheduling.

## Contents
- `__init__.py`: package marker.
- `gemini_service.py`: `GeminiService`, one per call. Finds context in Pinecone, links
  speech-to-text, Gemini and text-to-speech, keeps the transcript, and decides when to hang up.
- `speech_to_text.py`: `STTService`, streams caller audio to Google and calls back with finished
  sentences.
- `text_to_speech.py`: `TTSService`, turns a reply into audio chunks for Twilio.
- `call_service.py`: `initiate_outbound_call`, dials through Twilio. Returns `False` instead of
  raising.
- `scheduler.py`: finds due consultations and dials them. It has endpoints but lives here, not in
  `routes/`.
- `session_state.py`: `session_state_store`, in-memory state for live calls, including which
  Twilio events were already handled.
- `escalation_service.py`: `notify_doctor`, the SMS alert. Uses the number it is given, or
  `DOCTOR_ALERT_PHONE_NUMBER` if there is none.
- `embedding_service.py`: turns text into a 768-number vector with Vertex AI.
- `pinecone_service.py`: stores and searches consultation chunks. Creates the index if it is
  missing.
- `gcs_service.py`: stores PDFs in Google Cloud Storage. Creates the bucket if it is missing.
- `pdf_parser.py`: extracts text from a PDF.

## How it fits in
Called from `routes/`. All clients read their keys from `config/settings.py`.

## Gotchas
- Speech recognised while the agent is talking is ignored, to avoid hearing its own echo. Patients
  can't interrupt it.
- The call ends when Gemini's reply contains "goodbye". Changing the prompt can break hanging up.
- Building the Pinecone or Cloud Storage client makes network calls and may create resources.
