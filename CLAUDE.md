# AuraHealth (cheeseHacks26)

An AI agent that phones patients after a doctor's visit, asks how they are doing, and alerts the doctor when something sounds wrong.

Built for doctors at the CheeseHacks 2026 hackathon. A doctor uploads a consultation PDF and picks a follow-up time.
When it is due, the backend calls the patient through Twilio, holds a spoken conversation using Google speech services
and Gemini, rates the urgency, and updates the dashboard. High urgency also sends the doctor an SMS.

## Commands

```bash
# Backend (http://localhost:8000). Must start from inside backend/, imports are `config.*`, `routes.*`
python -m venv venv && source venv/bin/activate     # Windows: venv\Scripts\activate
pip install -r requirements.txt
cp .env.example .env
cd backend && uvicorn main:app --reload

# Frontend (http://localhost:3000)
cd frontend && npm install && npm run dev

# Both at once: startup.sh (macOS/Linux) or startup.bat (Windows)

# From the project root: every check. This is the definition of "done".
bash scripts/verify.sh
```

## Layout

Every folder has its own `CLAUDE.md`, and each one builds on those below it. This file is the top.
Start here and go deeper only when you need detail. Rules: `.claude/rules/context-sync.md`.

| Path | What it is |
|---|---|
| `backend/` | FastAPI API, Twilio webhooks, live call handling, scheduler |
| `frontend/` | Next.js doctor dashboard, one page |
| `render.yaml` | Render deployment: the API, and a cron job that triggers due calls every 15 minutes |
| `Dockerfile` | Container build of the backend |
| `requirements.txt` | Backend dependencies. It lives at the root, not in `backend/` |
| `test_workflow.py` | Manual script against a running server. It can place a real call, and its upload fields are out of date |
| `test.py` | Manual database connection check. Reads `DATABASE_CLOUD_URL`, which nothing else uses |
| `*.pdf` | Two sample consultation reports for demos |
| `docs/specs/` | One spec per feature, from `_TEMPLATE.md` |
| `scripts/verify.sh` | Compiles the backend, then builds the frontend. CI runs the same script |
| `TODO.md` | The whole plan for agents: goal, scope, every feature in build order |
| `PROGRESS.md` | Where we are now, for the user: current task, next task, completed |
| `DECISIONS.md` | Why things are the way they are. Check before proposing a design change |
| `THREATS.md` | Open threats by level, fixed ones at the bottom |
| `.claude/rules/` | Working rules, loaded automatically |

## Keep the project files current

After every finished sub-task, feature or other change to the codebase, update these before moving
on, without being asked. Commit them together with the change.

| File | What to do |
|---|---|
| `PROGRESS.md` | Tick the sub-task and update the status bar. Move a task to Completed only when every sub-task is ticked, then set Next from `TODO.md` |
| `TODO.md` | Change a feature's status when it starts, pauses or finishes. Add features the user agreed to |
| `DECISIONS.md` | Add an entry for each important technical choice: what we chose and why |
| `THREATS.md` | Log new threats, close fixed ones |
| Nested `CLAUDE.md` files | Update the changed folder's file, then its parents if their summary changed |

Read `PROGRESS.md` first in every session, then `TODO.md` to pick or plan work. If a file needs no change, leave it alone. Write only
what happened. If you're unsure a decision was final, mark it `Proposed`.

## Git workflow

- Never commit directly to `main`. Start each piece of work on a branch: `feat/<short-desc>`,
  `fix/<short-desc>`, `exp/<short-desc>` or `chore/<short-desc>`. HIGH threats get their own branch.
- One logical change per commit, made as each unit of work is finished.
- Conventional messages: `feat:`, `fix:`, `refactor:`, `test:`, `exp:`, `docs:`, `chore:`. Subject
  under 72 characters, no period at the end.
- Merge through a pull request. Merging is the user's call.
- Never force-push or hard-reset without explicit confirmation.

## Building a feature

1. Agree on the design first. Write a spec in `docs/specs/` for anything bigger than a small change.
   Mark it `in-progress` in `TODO.md` and make it the current task in `PROGRESS.md`, split into
   sub-tasks.
2. Write tests for the acceptance criteria, then implement.
3. Run `bash scripts/verify.sh` before committing. Fix the code, not the check: never skip, delete
   or loosen a test to get a pass.
4. Fix every open HIGH and MEDIUM threat, then push and open the PR.
5. Report what actually ran. Never claim a pass you didn't see.

## Threats

- Secrets live only in `.env`, which is gitignored. List every variable in `.env.example` with a
  dummy value.
- Log anything that harms production or could in `THREATS.md` as you notice it, and tell the user.
- HIGH: stop and fix it now on its own branch. MEDIUM: fix it on the feature branch before the PR.
  LOW: fix it when convenient. Name the IDs fixed in the PR description. Full steps:
  `.claude/rules/threats.md`.

## Project-specific rules

- Run a single backend worker. Live call state is held in memory (`backend/services/session_state.py`).
- Audio is 8 kHz mu-law in both directions, because that is what Twilio streams. Speech settings must match.
- `HOST_DOMAIN` has no scheme. Twilio must be able to reach it, so local calls need a tunnel such as ngrok.
- Anything that dials or sends an SMS costs money and reaches a real person. Never run it as a test
  without the user's approval.
- On Supabase, use the session pooler connection string. Render can't reach the direct IPv6 host.
