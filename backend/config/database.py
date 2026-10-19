from sqlalchemy import create_engine
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker
from pathlib import Path

from config.settings import settings

database_url = settings.DATABASE_URL
# Hosted Postgres (e.g. Render) hands out plain postgres:// / postgresql:// URLs, which SQLAlchemy
# would resolve to psycopg2. Pin them to the psycopg (v3) driver we ship.
if database_url.startswith("postgres://"):
    database_url = database_url.replace("postgres://", "postgresql+psycopg://", 1)
elif database_url.startswith("postgresql://"):
    database_url = database_url.replace("postgresql://", "postgresql+psycopg://", 1)
if database_url.startswith("sqlite:///./"):
    # Resolve relative sqlite paths against the repository root.
    relative_db_path = database_url.replace("sqlite:///./", "", 1)
    root_dir = Path(__file__).resolve().parents[2]
    database_url = f"sqlite:///{(root_dir / relative_db_path).resolve().as_posix()}"

engine_kwargs = {}
if database_url.startswith("sqlite"):
    engine_kwargs["connect_args"] = {"check_same_thread": False}

engine = create_engine(database_url, pool_pre_ping=True, **engine_kwargs)
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

Base = declarative_base()

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
