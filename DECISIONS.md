# Decisions

Important choices about how this project is built, and why. Append-only: never rewrite an old entry: add a new one
that supersedes it.

```
## ADR-001: <the decision in a few words>
Date: YYYY-MM-DD
Status: Proposed | Accepted | Superseded by ADR-NNN
Context: what forced a choice
Decision: what we chose
Alternatives considered: what lost, and why
Consequences: what this makes easier and harder
```

---

The entries below were reconstructed on 2026-12-23 from the code, comments and git history. "Not recorded"
means the reason was never written down.

## ADR-001: One backend worker with call state in memory
Date: 2026-10-19
Status: Accepted
Context: A live call needs shared state between the webhook and the audio stream
Decision: Keep it in `session_state.py` and run exactly one worker
Alternatives considered: Not recorded
Consequences: Simple, but the backend can't scale out, and a restart drops live calls

## ADR-002: Render cron polls for due calls
Date: 2026-10-19
Status: Accepted
Context: Follow-ups must fire on time after moving off Google Cloud Scheduler
Decision: A Render cron job requests `/trigger-followups` every 15 minutes
Alternatives considered: Google Cloud Scheduler, used before
Consequences: No job queue to run. Calls can be up to 15 minutes late

## ADR-003: Paid Render plan for the API
Date: 2026-10-19
Status: Accepted
Context: Free instances sleep after 15 idle minutes, which would drop calls and the scheduler
Decision: Use the starter plan
Alternatives considered: The free plan
Consequences: Monthly cost

## ADR-004: Supabase Postgres with row level security and no policies
Date: 2026-10-19
Status: Accepted
Context: Supabase exposes public tables through its own REST API
Decision: Enable row level security on every table at startup. The backend's role bypasses it
Alternatives considered: Not recorded
Consequences: The REST API is locked out. Tables are created at startup, with no migrations

## ADR-005: Triage failure counts as high urgency
Date: 2026-03-01
Status: Accepted
Context: The triage model can fail or return unusable output
Decision: Treat a failed analysis as high, so a doctor looks at it
Alternatives considered: Not recorded
Consequences: Some false alarms, no silently lost patient
