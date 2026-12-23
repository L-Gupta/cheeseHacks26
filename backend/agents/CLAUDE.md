# backend/agents/

## Purpose
What the AI is told, and how a finished call is rated.

## Contents
- `__init__.py`: package marker.
- `prompts.py`: `get_system_prompt` for the caller, "Emily", and `TRIAGE_PROMPT`.
- `triage_logic.py`: `TriageAnalyzer.analyze_call`, returns urgency, whether a doctor is needed,
  and a summary.

## How it fits in
`services/gemini_service.py` uses the system prompt. `routes/twilio_webhook.py` runs the triage.

## Gotchas
- Triage must return JSON with `urgency`, `requires_doctor` and `summary`. Keep the prompt and the
  parser in step.
