#!/usr/bin/env bash
# One-command check of the whole repo. Stops at the first failure.
#   bash scripts/verify.sh
# Set PYTHON to choose the interpreter (default: the nearest venv, then PATH).
set -euo pipefail

ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
RAN=0

section() { printf '\n=== %s ===\n' "$1"; }
fail()    { printf '\nVERIFY FAILED: %s\n' "$1" >&2; exit 1; }
run()     { local name="$1"; shift; section "$name"; "$@" || fail "$name"; RAN=$((RAN + 1)); }

find_python() {
  local c
  for c in "${PYTHON:-}" "$1"/{.venv,venv}/{Scripts/python.exe,bin/python} \
           "$ROOT"/{.venv,venv}/{Scripts/python.exe,bin/python} python3 python; do
    # Run it: on Windows, python3 can be a Store stub that exists but doesn't work.
    if [[ -n "$c" ]] && "$c" -c "" >/dev/null 2>&1; then echo "$c"; return; fi
  done
  return 1
}

PY="$(find_python "$ROOT")" || fail "no working Python found"
cd "$ROOT"
run "backend: compile" "$PY" -m compileall -q backend
cd "$ROOT/frontend"
[[ -d node_modules ]] || fail "frontend: node_modules missing (run npm ci)"
run "frontend: build" env CI=1 npm run --silent build

section "done"
echo "All $RAN checks passed."
