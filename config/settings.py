"""Centralised settings loaded from environment variables."""

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

    # GitLab
    gitlab_url: str = "https://gitlab.com"
    gitlab_token: str
    gitlab_webhook_secret: str = ""
    gitlab_project_id: int = 0

    # Elasticsearch
    elasticsearch_url: str
    elasticsearch_api_key: str
    elasticsearch_index_errors: str = "production-errors"
    elasticsearch_index_coverage: str = "coverage-reports"

    # Google Cloud
    google_cloud_project: str = ""
    vertex_ai_location: str = "us-central1"

    # Application
    app_env: str = "development"
    log_level: str = "INFO"
    port: int = 8080
    coverage_threshold: int = 80
    error_lookback_days: int = 30
    top_n_errors: int = 50
    priority_queue_size: int = 10


settings = Settings()
