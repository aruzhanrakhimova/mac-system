from pydantic_settings import BaseSettings

class Settings(BaseSettings):
    DATABASE_URL: str = "sqlite+aiosqlite:///./mac.db"
    SECRET_KEY: str = "mac-system-secret-key-2026"
    DEBUG: bool = True

    class Config:
        env_file = ".env"

settings = Settings()
