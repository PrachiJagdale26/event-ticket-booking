"""Application factory: wires settings, database and routers together."""
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.config import Settings
from app import models  # noqa: F401  (registers models with Base.metadata)
from app.database import Base, build_engine, build_session_factory
from app.cli import create_admin, seed_demo_events
from app.errors import register_error_handlers
from app.frontend import mount_frontend
from app.routers import auth, bookings, events


def create_app(settings: Settings | None = None) -> FastAPI:
    settings = settings or Settings()

    app = FastAPI(title="Event Ticket Booking API", version="1.0.0")
    app.state.settings = settings

    engine = build_engine(settings.database_url)
    Base.metadata.create_all(engine)
    app.state.session_factory = build_session_factory(engine)
    _bootstrap_data(app.state.session_factory, settings)

    app.add_middleware(
        CORSMiddleware,
        allow_origins=settings.cors_origin_list,
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )

    register_error_handlers(app)
    app.include_router(auth.router)
    app.include_router(events.router)
    app.include_router(bookings.router)

    @app.get("/api/health", tags=["health"])
    def health() -> dict[str, str]:
        return {"status": "ok"}

    # Registered last so it never shadows an API route.
    mount_frontend(app, settings.frontend_dist)

    return app


def _bootstrap_data(session_factory, settings: Settings) -> None:
    """Optional first-run data driven by environment variables (safe to repeat)."""
    if settings.admin_email and settings.admin_password:
        create_admin(session_factory, settings.admin_name, settings.admin_email, settings.admin_password)
    if settings.seed_demo:
        seed_demo_events(session_factory)
