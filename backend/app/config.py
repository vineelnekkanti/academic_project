from pydantic_settings import BaseSettings
from functools import lru_cache


class Settings(BaseSettings):
    # Application
    app_env: str = "development"
    app_port: int = 8000
    app_secret_key: str
    app_allowed_origins: list[str] = ["http://localhost:5173"]

    # Database
    database_url: str
    database_test_url: str = ""

    # Auth / JWT
    jwt_secret_key: str
    jwt_algorithm: str = "HS256"
    jwt_access_token_expire_minutes: int = 30
    jwt_refresh_token_expire_days: int = 7

    # Email
    smtp_host: str = "smtp.gmail.com"
    smtp_port: int = 587
    smtp_user: str = ""
    smtp_password: str = ""
    email_from: str = "noreply@academicode.app"
    email_from_name: str = "AcademiCode"

    # OpenAI
    openai_api_key: str = ""
    openai_model: str = "gpt-4o-mini"
    ai_max_tokens_per_response: int = 500
    ai_monthly_budget_usd: float = 20.0

    # Code Sandbox
    sandbox_timeout_seconds: int = 30
    sandbox_memory_limit_mb: int = 128
    sandbox_cpu_quota: float = 0.5
    python_runner_url: str = "http://localhost:8001"
    r_runner_url: str = "http://localhost:8002"

    # GCP
    gcp_project_id: str = ""
    gcp_region: str = "us-central1"

    # Sentry
    sentry_dsn: str = ""

    # Feature Flags
    feature_ai_tutor_enabled: bool = True
    feature_ai_grading_enabled: bool = True
    feature_mfa_enabled: bool = False

    class Config:
        env_file = ".env"
        env_file_encoding = "utf-8"


@lru_cache
def get_settings() -> Settings:
    return Settings()
