from pathlib import Path

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse, Response
from config.settings import settings
from config.database import engine, Base, enable_row_level_security
from routes import followups, twilio_webhook, patient_routes, upload
from services import scheduler

app = FastAPI(
    title=settings.APP_NAME,
    description="Backend for AI Patient Follow-up Agent hosted on Render"
)


@app.on_event("startup")
def init_db():
    # Run at startup (not import time) so a slow/unreachable DB doesn't crash the boot
    # before uvicorn binds the port.
    try:
        Base.metadata.create_all(bind=engine)
        enable_row_level_security()
    except Exception as e:
        print(f"DB init failed: {e}")

cors_origins = [o.strip().rstrip("/") for o in settings.CORS_ORIGINS.split(",") if o.strip()] or ["*"]

app.add_middleware(
    CORSMiddleware,
    allow_origins=cors_origins,
    allow_credentials=cors_origins != ["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

# Connect Routes
app.include_router(followups.router)
app.include_router(patient_routes.router)
app.include_router(twilio_webhook.router)
app.include_router(scheduler.router)
app.include_router(upload.router)

FAVICON_PATH = Path(__file__).resolve().parents[1] / "frontend" / "src" / "app" / "favicon.ico"


@app.get("/")
def read_root():
    return {"status": "ok", "app": settings.APP_NAME}


@app.get("/favicon.ico", include_in_schema=False)
def favicon():
    if FAVICON_PATH.exists():
        return FileResponse(FAVICON_PATH)
    return Response(status_code=204)

if __name__ == "__main__":
    import uvicorn
    # Hosting platforms (Render, etc.) provide the port via the PORT env var
    import os
    port = int(os.environ.get("PORT", 8000))
    uvicorn.run("main:app", host="0.0.0.0", port=port, reload=settings.DEBUG)
