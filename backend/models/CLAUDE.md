# backend/models/

## Purpose
SQLAlchemy models. Each file defines one table.

## Contents
- `__init__.py`: package marker.
- `patient.py`: `Patient`. The phone number is unique and identifies a returning patient.
- `consultation.py`: `Consultation`: PDF link, extracted text, follow-up time and status.
- `call_log.py`: `CallLog`: transcript, summary, urgency and duration of one call.

## How it fits in
A patient has many consultations, and a consultation has many call logs.

## Gotchas
- `Consultation.status` is a plain string: `pending`, `calling`, `completed`, `escalated`, or
  whatever the dashboard sends.
