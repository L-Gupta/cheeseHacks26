# backend/config/

## Purpose
Configuration shared by the whole backend.

## Contents
- `__init__.py`: package marker.
- `settings.py`: `settings`, read from the root `.env`. Strips the scheme from `HOST_DOMAIN`.
- `database.py`: engine, `SessionLocal`, `Base`, `get_db`, and `enable_row_level_security`.
  Rewrites Postgres URLs to use the psycopg driver.

## How it fits in
Imported by almost every module.

## Gotchas
- With no `DATABASE_URL` it falls back to a local SQLite file, where row level security is
  skipped.
