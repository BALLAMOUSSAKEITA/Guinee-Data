from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8", extra="ignore")

    app_name: str = "Data Guinée API"
    app_version: str = "0.1.0"
    debug: bool = False

    database_url: str = "postgresql+asyncpg://dataguinee:dataguinee@localhost:5432/dataguinee"
    redis_url: str = "redis://localhost:6379/0"

    s3_endpoint: str = "http://localhost:9000"
    s3_access_key: str = "minioadmin"
    s3_secret_key: str = "minioadmin"
    s3_bucket: str = "dataguinee"
    s3_region: str = "us-east-1"

    cors_origins: list[str] = ["http://localhost:3000"]

    secret_key: str = "change-me-in-production"
    jwt_algorithm: str = "HS256"
    access_token_expire_minutes: int = 30
    refresh_token_expire_days: int = 7

    login_rate_limit: int = 5
    login_rate_window_seconds: int = 900

    max_resource_size_mb: int = 100
    max_dataset_size_mb: int = 500

    frontend_url: str = "http://localhost:3000"
    smtp_enabled: bool = False
    smtp_host: str = "localhost"
    smtp_port: int = 587
    smtp_user: str = ""
    smtp_password: str = ""
    smtp_from: str = "noreply@data.gouv.gn"
    smtp_use_tls: bool = True

    api_rate_limit_anon: int = 100
    api_rate_limit_key: int = 1000


settings = Settings()
