from pydantic import BaseModel

class Settings(BaseModel):
    app_name: str = "OpsDeck Suite"
    environment: str = "local"
    api_version: str = "0.1.0"

settings = Settings()
