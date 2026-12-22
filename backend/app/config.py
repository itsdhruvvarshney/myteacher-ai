from typing import Literal
from urllib.parse import urlsplit

from pydantic import SecretStr, model_validator
from pydantic_settings import BaseSettings, SettingsConfigDict


class DatabaseSettings(BaseSettings):
    model_config = SettingsConfigDict(env_file="../.env", extra="ignore", hide_input_in_errors=True)
    environment: Literal["development", "test", "production"] = "development"
    database_url: SecretStr

    @model_validator(mode="after")
    def postgresql(self):
        if not self.database_url.get_secret_value().startswith("postgresql+psycopg://"):
            raise ValueError("PostgreSQL with psycopg is required")
        return self


class WorkerSettings(DatabaseSettings):
    object_endpoint: str
    object_access_key: str = "teacher-storage"
    object_secret: SecretStr
    upload_max_bytes: int = 20 * 1024 * 1024
    job_lease_seconds: int = 60
    job_max_attempts: int = 3
    job_poll_seconds: float = 2.0

    @model_validator(mode="after")
    def worker_limits(self):
        if not 1 <= self.upload_max_bytes <= 100 * 1024 * 1024 or not self.object_secret:
            raise ValueError("Invalid storage settings")
        if self.environment == "production" and urlsplit(self.object_endpoint).scheme != "https":
            raise ValueError("Private storage requires HTTPS in production")
        if self.job_poll_seconds <= 0 or min(self.job_lease_seconds, self.job_max_attempts) < 1:
            raise ValueError("Invalid worker limits")
        return self


class Settings(WorkerSettings):
    app_secret: SecretStr
    frontend_origin: str = "http://localhost:5173"
    oidc_issuer: str
    oidc_authorization_endpoint: str
    oidc_token_endpoint: str
    oidc_jwks_uri: str
    oidc_client_id: str
    oidc_client_secret: SecretStr | None = None
    oidc_redirect_uri: str
    secure_cookies: bool = True
    login_minutes: int = 10
    session_minutes: int = 480
    idle_minutes: int = 30
    auth_requests_per_minute: int = 20

    @model_validator(mode="after")
    def safety(self):
        if len(self.app_secret.get_secret_value()) < 32:
            raise ValueError("APP_SECRET must contain at least 32 random characters")
        if (
            self.idle_minutes > self.session_minutes
            or min(
                self.idle_minutes,
                self.login_minutes,
                self.auth_requests_per_minute,
            )
            < 1
        ):
            raise ValueError("Invalid lifecycle limits")
        urls = [
            self.frontend_origin,
            self.oidc_issuer,
            self.oidc_authorization_endpoint,
            self.oidc_token_endpoint,
            self.oidc_jwks_uri,
            self.oidc_redirect_uri,
        ]
        for value in urls:
            parsed = urlsplit(value)
            if (
                parsed.scheme not in ("http", "https")
                or not parsed.hostname
                or parsed.username
                or parsed.password
                or parsed.fragment
                or parsed.query
            ):
                raise ValueError("Invalid configured URL")
        origin = urlsplit(self.frontend_origin)
        if urlsplit(self.oidc_redirect_uri).path != "/api/v1/auth/callback":
            raise ValueError("Invalid OIDC callback path")
        if origin.path or origin.query or origin.fragment:
            raise ValueError("FRONTEND_ORIGIN must be an origin without a trailing slash")
        if self.environment == "production":
            if not self.secure_cookies or any(urlsplit(v).scheme != "https" for v in urls):
                raise ValueError("Production requires HTTPS and secure cookies")
            if not self.oidc_client_secret or not self.oidc_client_secret.get_secret_value().strip():
                raise ValueError("Production requires a confidential OIDC client")
        return self
