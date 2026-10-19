from sqlalchemy import create_engine, text
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker
from pathlib import Path

from config.settings import settings

database_url = settings.DATABASE_URL
# Supabase / hosted Postgres hand out plain postgres:// / postgresql:// URLs, which SQLAlchemy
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

is_sqlite = database_url.startswith("sqlite")
is_postgres = database_url.startswith("postgresql")

engine_kwargs = {}
if is_sqlite:
    engine_kwargs["connect_args"] = {"check_same_thread": False}
elif is_postgres:
    # Keep the pool small: Supabase's pooler caps client connections per project.
    engine_kwargs.update(pool_pre_ping=True, pool_size=5, max_overflow=5, pool_recycle=300)
    if "+psycopg://" in database_url and ":6543/" in database_url:
        # Supabase transaction pooler (port 6543) runs PgBouncer in transaction mode,
        # which does not support server-side prepared statements.
        engine_kwargs["connect_args"] = {"prepare_threshold": None}

engine = create_engine(database_url, **engine_kwargs)
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

Base = declarative_base()


def enable_row_level_security():
    """
    Supabase exposes the `public` schema through its auto-generated REST API, so tables without
    RLS are readable with the public anon key. The backend connects as the `postgres` role, which
    bypasses RLS, so turning it on (with no policies) locks the REST API out without affecting us.
    """
    if not is_postgres:
        return
    try:
        with engine.begin() as conn:
            for table in Base.metadata.sorted_tables:
                conn.execute(text(f'ALTER TABLE "{table.name}" ENABLE ROW LEVEL SECURITY'))
    except Exception as e:
        print(f"Warning: could not enable row level security: {e}")


def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
