from functools import lru_cache

from pydantic_settings import BaseSettings, SettingsConfigDict


class DBSettings(BaseSettings):
    los_db_user: str
    los_db_password: str
    los_db_host: str
    los_db_port: int
    los_db_name: str
    sqlite_db_url: str = "sqlite:///database.db"

    model_config = SettingsConfigDict(env_file=".env")


@lru_cache
def get_settings():
    return DBSettings()
