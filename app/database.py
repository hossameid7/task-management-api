"""
Database Configuration and Session Management
==============================================
Sets up SQLAlchemy engine, session factory, and provides
dependency injection for database sessions.
"""

from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, declarative_base
from sqlalchemy.pool import QueuePool
from contextlib import contextmanager

from app.config import get_settings

# Load application settings
settings = get_settings()

# Create SQLAlchemy engine with connection pooling
# QueuePool is production-ready and handles concurrent requests efficiently
engine = create_engine(
    settings.DATABASE_URL,
    poolclass=QueuePool,
    pool_size=settings.DB_POOL_SIZE,
    max_overflow=settings.DB_MAX_OVERFLOW,
    pool_pre_ping=True,  # Verify connections before use
    echo=settings.DEBUG,  # Log SQL queries in debug mode
)

# Session factory - autocommit=False for transaction management
SessionLocal = sessionmaker(
    autocommit=False,
    autoflush=False,
    bind=engine,
)

# Base class for all ORM models (compatible with SQLAlchemy 2.0)
Base = declarative_base()


def get_db():
    """
    Dependency that provides database session for FastAPI routes.
    Ensures session is properly closed after request completion.
    
    Usage:
        @router.get("/items")
        def get_items(db: Session = Depends(get_db)):
            return db.query(Item).all()
    """
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


@contextmanager
def get_db_context():
    """
    Context manager for database sessions outside of FastAPI routes.
    Useful for background tasks, scripts, and tests.
    
    Usage:
        with get_db_context() as db:
            users = db.query(User).all()
    """
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


def init_db():
    """
    Initialize database by creating all tables.
    Called during application startup.
    """
    Base.metadata.create_all(bind=engine)
