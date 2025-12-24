import os
from typing import Optional, Any
from dotenv import load_dotenv
from pydantic_settings import BaseSettings

# Load environment variables before class definition
load_dotenv()

class Settings(BaseSettings):
    PROJECT_NAME: str = "Smart Document API"
    API_V1_STR: str = "/api/v1"
    
    # Database settings
    SQLALCHEMY_DATABASE_URI: Optional[str] = os.getenv("SQLALCHEMY_DATABASE_URI")
    psycopg_conn_str: Optional[str] = os.getenv("PSYCOPG_CONN_STR", "")
    SQLALCHEMY_POOL_SIZE: int = int(os.getenv("SQLALCHEMY_POOL_SIZE") or 100)
    SQLALCHEMY_POOL_MAX_OVERFLOW: int = int(os.getenv("SQLALCHEMY_POOL_MAX_OVERFLOW") or 650)

    # OpenAI settings
    OPENAI_API_KEY: Optional[str] = os.getenv("OPENAI_API_KEY")
    OPENAI_ASSISTANT_ID: Optional[str] = os.getenv("OPENAI_ASSISTANT_ID")
    
    # JWT settings
    JWT_PUBLIC_KEY: Optional[str] = os.getenv("JWT_PUBLIC_KEY")

    class Config:
        env_file = ".env"
        extra = "allow"

settings = Settings()
