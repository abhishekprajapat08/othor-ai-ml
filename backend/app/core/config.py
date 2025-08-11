import os
from typing import Optional
from pydantic_settings import BaseSettings

class Settings(BaseSettings):
    # File upload settings
    MAX_FILE_SIZE: int = 52428800  # 50MB
    UPLOAD_DIR: str = "./data"
    MODEL_DIR: str = "./models"
    
    # API settings
    API_V1_STR: str = "/api/v1"
    PROJECT_NAME: str = "Mini AI Analyst API"
    
    # CORS settings
    BACKEND_CORS_ORIGINS: list = ["http://localhost:3000", "http://127.0.0.1:3000"]
    
    # ML settings
    RANDOM_STATE: int = 42
    TEST_SIZE: float = 0.2
    
    class Config:
        env_file = ".env"

settings = Settings()

# Ensure directories exist
os.makedirs(settings.UPLOAD_DIR, exist_ok=True)
os.makedirs(settings.MODEL_DIR, exist_ok=True)
