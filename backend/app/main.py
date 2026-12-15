"""Application factory: wires settings, database and routers together."""
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.config import Settings
from app import models  # noqa: F401  (registers models with Base.metadata)
from app.database import Base, build_engine, build_session_factory
from app.errors import register_error_handlers
from app.routers import auth, bookings, events


def create_app(settings: Settings | None = None) -> FastAPI:
    settings = settings or Settings()

    app = FastAPI(title="Event Ticket Booking API", version="1.0.0")
    app.state.settings = settings

    engine = build_engine(settings.database_url)
    Base.metadata.create_all(engine)
    app.state.session_factory = build_session_factory(engine)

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

    return app
