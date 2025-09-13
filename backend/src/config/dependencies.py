from sqlalchemy.orm import Session

from src.config.sqlite_db import get_db

from src.config.settings import get_settings

from typing import Generator


def get_database_session() -> Generator[Session, None, None]:
    """Dependency to get database session"""
    db_instance = get_db(get_settings().sqlite_db_url)
    with db_instance.get_session() as session:
        yield session
