"""Database connection and session management for SQLModel with PostgreSQL."""

import os
from typing import Generator
from sqlmodel import SQLModel, create_engine, Session

# Load environment variables from .env file
try:
    from dotenv import load_dotenv
    load_dotenv()
except ImportError:
    pass

# Import models to register them with SQLModel metadata
from .models import User, Task, Conversation, Message  # noqa: F401

# Database URL from environment variable
DATABASE_URL = os.getenv(
    "DATABASE_URL",
    "sqlite:///./todo.db"  # Fallback to SQLite for local development
)

# Support both PostgreSQL and SQLite
if DATABASE_URL.startswith("postgresql"):
    engine = create_engine(DATABASE_URL, echo=False)
else:
    # SQLite doesn't support check_same_thread=False for async
    engine = create_engine(DATABASE_URL, echo=False, connect_args={"check_same_thread": False})


def get_db() -> Generator[Session, None, None]:
    """Dependency to get database session."""
    with Session(engine) as session:
        yield session


def init_db() -> None:
    """Initialize database tables."""
    SQLModel.metadata.create_all(engine)
