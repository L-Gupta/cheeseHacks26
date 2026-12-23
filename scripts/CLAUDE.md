# scripts/

## Purpose
Developer scripts, run from the project root.

## Contents
- `verify.sh`: Compiles the backend, then builds the frontend. Stops at the first failure.

## How it fits in
CI (`.github/workflows/ci.yml`) runs `verify.sh`, so a local pass and a CI pass mean the same
thing.

## Gotchas
- There are no automated backend tests, so a pass does not show that calls work.
- `npm run lint` is not included: it reports 3 errors in `frontend/src/app/page.tsx`. Add it once
  they are fixed.
