"""FastAPI application factory and entrypoint."""
from __future__ import annotations

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from .config import settings
from .database import Base, SessionLocal, engine
from .routers import carriers, loads, metrics
from .seed import seed_loads


def create_app() -> FastAPI:
    Base.metadata.create_all(bind=engine)

    # Seed the load board on first boot (no-op if already populated).
    db = SessionLocal()
    try:
        seed_loads(db)
    finally:
        db.close()

    app = FastAPI(
        title="Inbound Carrier Sales API",
        description="Backend API for inbound carrier sales: load search, carrier verification, rate negotiation, and call metrics.",
        version="1.0.0",
    )

    app.add_middleware(
        CORSMiddleware,
        allow_origins=settings.cors_origins_list,
        allow_credentials=False,
        allow_methods=["*"],
        allow_headers=["*"],
    )

    app.include_router(loads.router)
    app.include_router(carriers.router)
    app.include_router(metrics.router)

    @app.get("/health", tags=["meta"])
    def health() -> dict[str, str]:
        return {"status": "ok"}

    @app.get("/", tags=["meta"])
    def root() -> dict[str, str]:
        return {"name": "Inbound Carrier Sales API", "docs": "/docs", "health": "/health"}

    return app


app = create_app()
