from pydantic_settings import BaseSettings
from functools import lru_cache


class Settings(BaseSettings):
    DB_HOST:     str = "127.0.0.1"   # YugabyteDB on same machine
    DB_PORT:     int = 5433
    DB_USER:     str = "yugabyte"
    DB_PASSWORD: str = "yugabyte"
    DB_NAME:     str = "expense_tracker"

    APP_NAME:    str  = "Expense Tracker API"
    DEBUG:       bool = True
    HOST:        str  = "0.0.0.0"
    PORT:        int  = 8000

    SECRET_KEY:                  str = "change_this_super_secret_key_in_production"
    ALGORITHM:                   str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 60 * 24 * 7

    FRONTEND_URL: str = "http://localhost:8000"

    class Config:
        env_file = ".env"
        extra    = "ignore"


@lru_cache()
def get_settings() -> Settings:
    return Settings()

settings = get_settings()
