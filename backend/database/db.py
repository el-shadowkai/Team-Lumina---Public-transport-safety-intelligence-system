from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, Session
from sqlalchemy.exc import SQLAlchemyError
from contextlib import contextmanager
import os

from .models import Base

# ─────────────────────────────────────────────
# Database URL
# ─────────────────────────────────────────────
BASE_DIR     = os.path.dirname(os.path.dirname(os.path.dirname(__file__)))
DATABASE_URL = f"sqlite:///{os.path.join(BASE_DIR, 'safesphere.db')}"

# ─────────────────────────────────────────────
# Engine & Session factory
# ─────────────────────────────────────────────
engine = create_engine(
    DATABASE_URL,
    connect_args={"check_same_thread": False},  # needed for SQLite + FastAPI
    echo=False,
)

SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)


# ─────────────────────────────────────────────
# Create all tables
# ─────────────────────────────────────────────
def init_db():
    """Create all tables if they don't exist."""
    Base.metadata.create_all(bind=engine)
    print("✅  Database initialised —", DATABASE_URL)


# ─────────────────────────────────────────────
# Dependency / context manager
# ─────────────────────────────────────────────
@contextmanager
def get_db():
    """Yield a database session and close it when done."""
    db: Session = SessionLocal()
    try:
        yield db
        db.commit()
    except SQLAlchemyError as e:
        db.rollback()
        raise e
    finally:
        db.close()


def get_db_session():
    """FastAPI-style dependency that yields a session."""
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()