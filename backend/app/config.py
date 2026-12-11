import os
from typing import List


class Settings:
    APP_NAME: str = "Eventra – Event Ticket Booking System"
    DATABASE_URL: str = os.getenv("DATABASE_URL", "sqlite:///./tickets.db")
    SECRET_KEY: str = os.getenv("JWT_SECRET_KEY", "eventra-dev-secret-change-in-production")
    ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = int(os.getenv("ACCESS_TOKEN_EXPIRE_MINUTES", "1440"))
    CORS_ORIGINS: List[str] = [
        origin.strip()
        for origin in os.getenv(
            "CORS_ORIGINS",
            "http://localhost:5173,http://127.0.0.1:5173,http://localhost:8000,http://127.0.0.1:8000",
        ).split(",")
        if origin.strip()
    ]


settings = Settings()
