"""Database connection and session management."""

from contextlib import contextmanager
from typing import Generator

from sqlalchemy import create_engine, event
from sqlalchemy.engine import Engine
from sqlalchemy.orm import Session, sessionmaker

from src.core.config import get_settings
from src.core.logging import get_logger

logger = get_logger(__name__)


# Global engine and session factory
_engine: Engine | None = None
_SessionLocal: sessionmaker | None = None


def init_database() -> None:
    """Initialize database connection pool."""
    global _engine, _SessionLocal
    
    settings = get_settings()
    
    logger.info("initializing_database", database_url=settings.database_url.split("@")[-1])
    
    _engine = create_engine(
        settings.database_url,
        pool_pre_ping=True,
        pool_size=5,
        max_overflow=10,
        echo=False,
    )
    
    # Register pgvector extension on connect
    @event.listens_for(_engine, "connect")
    def configure_connection(dbapi_conn, connection_record):
        """Configure connection settings."""
        cursor = dbapi_conn.cursor()
        try:
            cursor.execute("CREATE EXTENSION IF NOT EXISTS vector")
            dbapi_conn.commit()
        except Exception as e:
            logger.warning("pgvector_extension_warning", error=str(e))
        finally:
            cursor.close()
    
    _SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=_engine)
    
    logger.info("database_initialized")


def get_engine() -> Engine:
    """Get database engine instance."""
    if _engine is None:
        raise RuntimeError("Database not initialized. Call init_database() first.")
    return _engine


def get_session_factory() -> sessionmaker:
    """Get session factory."""
    if _SessionLocal is None:
        raise RuntimeError("Database not initialized. Call init_database() first.")
    return _SessionLocal


@contextmanager
def get_db() -> Generator[Session, None, None]:
    """Get database session context manager.
    
    Usage:
        with get_db() as db:
            db.query(Document).all()
    """
    if _SessionLocal is None:
        raise RuntimeError("Database not initialized. Call init_database() first.")
    
    session = _SessionLocal()
    try:
        yield session
        session.commit()
    except Exception:
        session.rollback()
        raise
    finally:
        session.close()


def close_database() -> None:
    """Close database connection pool."""
    global _engine
    
    if _engine:
        logger.info("closing_database")
        _engine.dispose()
        _engine = None
