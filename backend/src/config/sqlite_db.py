from functools import lru_cache

from sqlalchemy import create_engine
from sqlalchemy.orm import Session, sessionmaker
from contextlib import contextmanager
from typing import Generator


def create_database_engine(database_url: str = "sqlite:///database.db"):
    """Create SQLAlchemy engine"""
    engine = create_engine(database_url, echo=False)
    return engine


def create_database_session(engine):
    """Create SQLAlchemy session factory"""
    SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
    return SessionLocal


@lru_cache
def get_db(database_url: str = "sqlite:///database.db") -> "Database":
    """Get Database instance"""
    return Database(database_url)


class Database:
    def __init__(self, database_url: str = "sqlite:///database.db"):
        self.database_url = database_url
        self.engine = create_database_engine(database_url)
        self.SessionLocal = create_database_session(self.engine)

    @contextmanager
    def get_session(self) -> Generator[Session, None, None]:
        """Get database session with automatic cleanup"""
        session = self.SessionLocal()
        try:
            yield session
            session.commit()
        except Exception:
            session.rollback()
            raise
        finally:
            session.close()
