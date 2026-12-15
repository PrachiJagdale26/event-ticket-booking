"""Application settings, read from environment variables (or backend/.env)."""
from pathlib import Path

from pydantic import field_validator
from pydantic_settings import BaseSettings, SettingsConfigDict

BACKEND_DIR = Path(__file__).resolve().parent.parent


class Settings(BaseSettings):
    # Paths are anchored to the backend folder so the app behaves the same
    # whichever directory it is started from.
    model_config = SettingsConfigDict(env_file=BACKEND_DIR / ".env", extra="ignore")

    database_url: str = f"sqlite:///{(BACKEND_DIR / 'tickets.db').as_posix()}"
    jwt_secret: str = "dev-only-secret-change-me-in-production-please"
    jwt_algorithm: str = "HS256"
    jwt_expire_minutes: int = 120
    # Comma-separated list of origins allowed to call the API from a browser.
    cors_origins: str = "http://localhost:5173"

    # Folder with the built React app (frontend/dist). When set, the API also serves the UI.
    frontend_dist: str | None = None

    # Optional first admin, created (or promoted) on startup. Handy on hosts without a shell.
    admin_email: str | None = None
    admin_password: str | None = None
    admin_name: str = "Admin"
    # Add the sample events on startup (skips any that already exist).
    seed_demo: bool = False

    @field_validator("database_url")
    @classmethod
    def use_psycopg2_driver(cls, url: str) -> str:
        """Hosts such as Railway hand out postgres:// URLs; SQLAlchemy needs a dialect+driver."""
        for prefix in ("postgres://", "postgresql://"):
            if url.startswith(prefix):
                return "postgresql+psycopg2://" + url[len(prefix):]
        return url

    @property
    def cors_origin_list(self) -> list[str]:
        return [origin.strip() for origin in self.cors_origins.split(",") if origin.strip()]
