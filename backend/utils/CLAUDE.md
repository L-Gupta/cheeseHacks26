# backend/utils/

## Purpose
Small helpers with no outside dependencies.

## Contents
- `__init__.py`: package marker.
- `helpers.py`: JSON extraction from model output, US phone numbers to E.164, urgency and boolean
  parsing, text chunking.
- `logger.py`: `app_logger`. Nothing uses it: the code prints instead.
