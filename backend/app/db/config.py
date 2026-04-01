"""
Database Configuration and Session Management

Sets up SQLite for MVP with easy upgrade path to PostgreSQL.
Provides database session management for dependency injection.
"""

from os import getenv
from sqlalchemy import create_engine, inspect, text
from sqlalchemy.orm import sessionmaker, declarative_base
from dotenv import load_dotenv

load_dotenv()

# Database URL configuration
SQLALCHEMY_DATABASE_URL = getenv(
    "DATABASE_URL", 
    "sqlite:///./app.db"
)

# Create engine with appropriate settings for database type
if "postgresql" in SQLALCHEMY_DATABASE_URL:
    engine = create_engine(
        SQLALCHEMY_DATABASE_URL,
        pool_size=10,
        max_overflow=20,
    )
else:
    # SQLite
    engine = create_engine(
        SQLALCHEMY_DATABASE_URL,
        connect_args={"check_same_thread": False},
    )

# Session factory
SessionLocal = sessionmaker(
    autocommit=False,
    autoflush=False,
    bind=engine,
)

# Base class for all ORM models
Base = declarative_base()


def get_db():
    """
    Dependency injection for database sessions.
    Usage in endpoints: db: Session = Depends(get_db)
    """
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


def init_db():
    """
    Initialize database by creating all tables.
    Called at application startup.
    """
    Base.metadata.create_all(bind=engine)


def init_db():
    """Initialize database tables and apply lightweight schema backfills."""
    Base.metadata.create_all(bind=engine)
    _ensure_user_profile_preferred_languages_column()


def _ensure_user_profile_preferred_languages_column() -> None:
    inspector = inspect(engine)
    if "user_profiles" not in inspector.get_table_names():
        return

    columns = {column["name"] for column in inspector.get_columns("user_profiles")}
    if "preferred_languages" in columns:
        return

    with engine.begin() as connection:
        connection.execute(text("ALTER TABLE user_profiles ADD COLUMN preferred_languages JSON"))
