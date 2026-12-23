# frontend/src/app/

## Purpose
The whole dashboard.

## Contents
- `page.tsx`: `Home`, a client component with three tabs: dashboard, upload and call logs. Holds
  all state and API calls.
- `layout.tsx`: fonts and page metadata, including link previews.
- `globals.css`: Tailwind import and theme variables.

## How it fits in
Reads `/doctor/patients`, `/doctor/consultations` and `/doctor/call-logs`. Uploads to
`/upload/consultation`.

## Gotchas
- `NEXT_PUBLIC_API_URL` is fixed at build time and defaults to `http://localhost:8000`.
