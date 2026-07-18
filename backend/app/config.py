import os
from pydantic_settings import BaseSettings

class Settings(BaseSettings):
    PROJECT_NAME: str = "AgentShield AI"
    DATABASE_URL: str = "sqlite:///./agentshield.db"
    GITHUB_CLIENT_ID: str = os.getenv("GITHUB_CLIENT_ID", "mock_client_id")
    GITHUB_CLIENT_SECRET: str = os.getenv("GITHUB_CLIENT_SECRET", "mock_client_secret")
    GITHUB_REDIRECT_URI: str = os.getenv("GITHUB_REDIRECT_URI", "http://localhost:8000/api/auth/callback")
    SECRET_KEY: str = os.getenv("SECRET_KEY", "agentshield-super-secret-key-1234567890")
    ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 60 * 24 * 7  # 1 week

    # Mock settings for local/hackathon easy demonstration if keys not set
    ALLOW_MOCK_AUTH: bool = True

    class Config:
        env_file = ".env"

settings = Settings()
