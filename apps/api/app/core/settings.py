import os

from pydantic import BaseModel


class Settings(BaseModel):
    app_name: str = "OpsDeck Suite"
    api_version: str = "0.2.0"
    environment: str = os.getenv("OPSDECK_SUITE_ENV", "local")
    ai_provider: str = os.getenv("AI_PROVIDER", "none")
    cors_origins: list[str] = [
        origin.strip()
        for origin in os.getenv(
            "OPSDECK_SUITE_CORS_ORIGINS",
            "http://localhost:3000,http://127.0.0.1:3000",
        ).split(",")
        if origin.strip()
    ]


settings = Settings()
