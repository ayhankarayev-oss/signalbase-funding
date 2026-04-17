import os
from pydantic_settings import BaseSettings

class Settings(BaseSettings):
    PROJECT_NAME: str = "Mercato API"
    DATABASE_URL: str = os.getenv("DATABASE_URL", "sqlite:///./mercato.db")
    APIFY_API_KEY: str = os.getenv("APIFY_API_KEY", "")
    SIGNALBASE_API_KEY: str = os.getenv("SIGNALBASE_API_KEY", "")
    
    class Config:
        env_file = ".env"

settings = Settings()
