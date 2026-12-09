from functools import lru_cache

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    app_env: str = "development"
    app_name: str = "WeLoad24 API"
    secret_key: str
    access_token_minutes: int = 15
    refresh_token_days: int = 30
    database_url: str
    redis_url: str = "redis://127.0.0.1:6379/0"
    cors_origins: str = "http://localhost:3001"
    s3_endpoint_url: str | None = None
    s3_region: str = "us-east-1"
    s3_bucket: str = "weload24-private"
    s3_access_key: str | None = None
    s3_secret_key: str | None = None
    msg91_auth_key: str | None = None
    msg91_template_id: str | None = None
    otp_mode: str = "demo"
    demo_otp: str = "123456"
    razorpay_key_id: str | None = None
    razorpay_key_secret: str | None = None
    razorpay_webhook_secret: str | None = None
    google_maps_api_key: str | None = None
    maps_mode: str = "demo"
    exotel_sid: str | None = None
    exotel_api_key: str | None = None
    exotel_api_token: str | None = None
    admin_bootstrap_email: str | None = None
    admin_bootstrap_password: str | None = None

    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

    @property
    def cors_list(self) -> list[str]:
        return [item.strip() for item in self.cors_origins.split(",") if item.strip()]


@lru_cache
def get_settings() -> Settings:
    return Settings()
