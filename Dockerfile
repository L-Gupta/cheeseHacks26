FROM python:3.11-slim

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1

WORKDIR /app

# requirements.txt lives at the repo root
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY backend/ ./backend/

RUN useradd --create-home appuser && chown -R appuser /app
USER appuser

# The code imports as `config.*`, `routes.*`, ... so it must run from inside backend/.
# Keep a single worker: live call state is held in memory. PORT is injected by the host (Render, Cloud Run, ...).
WORKDIR /app/backend
CMD ["sh", "-c", "uvicorn main:app --host 0.0.0.0 --port ${PORT:-8000} --proxy-headers --forwarded-allow-ips='*'"]
