from pydantic_settings import BaseSettings
from functools import lru_cache


class Settings(BaseSettings):
    DATABASE_URL: str = "postgresql://postgres:password@localhost:5432/efficiency_db"
    GITLAB_WEBHOOK_TOKEN: str = "your_gitlab_token"
    JIRA_WEBHOOK_TOKEN: str = "your_jira_token"
    SONARQUBE_WEBHOOK_TOKEN: str = "your_sonarqube_token"

    class Config:
        env_file = ".env"


@lru_cache()
def get_settings():
    return Settings()
