# Threats

Anything that harms production or could: security holes, bugs, rough edges. How to handle each
level is in `.claude/rules/threats.md`.

IDs count up (T-01, T-02, ...) and are never reused. Once fixed, an entry shrinks to its ID and
title and moves to the bottom. Never write a secret's value or exploit steps here.

```
### T-01: <short title>
- **Found:** YYYY-MM-DD, on <branch>
- **Location:** <files or service>
- **Problem:** <what's wrong and what it could cause>
- **Fix:** <what needs to change>
```

## High

### T-01: The API has no login
- **Found:** 2026-12-23, on chore/project-template (already on main)
- **Location:** `backend/routes/`, `backend/services/scheduler.py`
- **Problem:** Endpoints that read patient data or start calls don't check who is asking
- **Fix:** Add doctor accounts, scope data to the doctor, and verify that webhook and scheduler requests are genuine

### T-02: A forced escalation doesn't alert the doctor
- **Found:** 2026-12-23, on chore/project-template (already on main)
- **Location:** `backend/routes/twilio_webhook.py`
- **Problem:** When the call itself flags a concern or breaks down, `requires_doctor` is set, but the SMS is sent only if triage also says `high`. The consultation is then marked completed
- **Fix:** Send the alert whenever `requires_doctor` is true, and mark the consultation escalated

### T-03: The alert SMS can go to an invalid number
- **Found:** 2026-12-23, on chore/project-template (already on main)
- **Location:** `backend/routes/twilio_webhook.py`, `backend/routes/upload.py`, `backend/services/escalation_service.py`
- **Problem:** The patient's `doctor_id` is used as the phone number. It defaults to the text `default-doctor`, so the SMS fails and `DOCTOR_ALERT_PHONE_NUMBER` is never used
- **Fix:** Store a real phone number for each doctor, and fall back to the configured number when it isn't valid

## Medium

### T-04: Calls that never connect are not retried
- **Found:** 2026-12-23, on chore/project-template (already on main)
- **Location:** `backend/services/scheduler.py`, `backend/services/call_service.py`
- **Problem:** A consultation is set to `calling` before dialling. If nobody answers, no stream starts, nothing changes the status back, and the patient is never called again
- **Fix:** Ask Twilio for a status callback, and retry or flag unanswered calls

## Low

### T-05: Unneeded files are committed
- **Found:** 2026-12-23, on chore/project-template (already on main)
- **Location:** `.DS_Store`, `ngrok-v3-stable-darwin-arm64.tgz`
- **Problem:** A 10 MB macOS program and a system file make every clone larger
- **Fix:** Delete both and ignore them

### T-06: Frontend lint fails
- **Found:** 2026-12-23, on chore/project-template (already on main)
- **Location:** `frontend/src/app/page.tsx`
- **Problem:** 3 `no-explicit-any` errors, so lint can't be part of the checks
- **Fix:** Add types for the API responses

## Fixed

One line each: `- T-01: <short title>`
