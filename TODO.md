# TODO: AuraHealth (cheeseHacks26)

The whole plan: scope, long-term goal, and every feature in build order. Written for the Claude
agents building the project. `PROGRESS.md` is the user's short view of where we are now.

> Drafted on 2026-12-23 from the README and the code. Features marked `paused` are suggestions the user
> has not agreed to. Change one to `todo` to approve it.

## Goal

Doctors know how every patient is doing after a visit without booking another appointment, and hear quickly about
the ones who are getting worse. Done means a scheduled call reliably reaches the patient, and every worrying call
reaches the doctor.

## Scope

**In scope:** consultation PDF upload, scheduled outbound calls, a spoken check-in grounded in the consultation, urgency triage,
doctor alerts, and the dashboard.

**Out of scope:** not recorded. To be decided by the user (for example real patient data, which would bring legal requirements).

## How agents use this file

1. Pick the first feature, top to bottom, that is `todo` and whose dependencies are all `done`.
   If one is already `in-progress`, continue that one instead.
2. Set it to `in-progress` and make it the current task in `PROGRESS.md`, with its sub-tasks.
3. When every sub-task is ticked, set it to `done`, then update Completed and Next in `PROGRESS.md`.
4. If nothing can be picked, stop and tell the user why.

| Status | Meaning |
|---|---|
| `todo` | Ready once its dependencies are done |
| `in-progress` | Being built |
| `paused` | Waiting on the user. Say what for |
| `human-only` | Agents must not touch it. Say why |
| `done` | Every sub-task finished |

Agents may change statuses and add features the user agreed to. Changing the goal, the scope or the
order is the user's call: suggest it, don't do it.

## Roadmap

Milestones in order, each one a usable step toward the goal. Features inside are in build order.

```
### Milestone 1: <what works at the end of it>
- **<Feature>** · slug: `<slug>` · status: todo · depends on: none
  - <what it does and why it's needed>
```

### Milestone 1: Hackathon demo, deployable
- **Call and triage flow** · slug: `call-flow` · status: done · depends on: none
  - Upload, scheduling, live call, triage, alert and dashboard.
- **Render, Vercel and Supabase deployment** · slug: `deployment` · status: done · depends on: `call-flow`
  - Configuration is in the repo. Whether it is live was not checked.

### Milestone 2: Safe and dependable
- **Reliable escalation** · slug: `escalation-fix` · status: paused · depends on: none
  - Every call that is flagged for a doctor sends the alert, and calls that never connect are retried. Covers T-02, T-03 and T-04.
- **Doctor login** · slug: `doctor-login` · status: paused · depends on: none
  - Doctors sign in and see only their own patients. Covers T-01.
- **Backend tests** · slug: `backend-tests` · status: paused · depends on: none
  - Scheduler, triage and webhook tests with Twilio, Google and Pinecone faked.

## Later

Ideas that aren't part of the plan yet. Agents don't pick from here.
