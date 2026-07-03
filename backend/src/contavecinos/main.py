"""Punto de entrada de la aplicación FastAPI (SPEC-007 §2)."""

from collections.abc import AsyncIterator
from contextlib import asynccontextmanager

from fastapi import FastAPI
from sqlalchemy.ext.asyncio import create_async_engine

from contavecinos.api.v1.health import router as health_router
from contavecinos.core.config import get_settings
from contavecinos.core.logging import configure_logging


@asynccontextmanager
async def lifespan(app: FastAPI) -> AsyncIterator[None]:
    """Crea el engine async al arrancar y lo libera al parar (PERF-12)."""
    settings = get_settings()
    engine = create_async_engine(
        settings.database_url.get_secret_value(),
        pool_size=2,  # PERF-12: pool mín 2
        max_overflow=8,  # PERF-12: pool máx 10 (2 + 8)
    )
    app.state.db_engine = engine
    yield
    await engine.dispose()


def create_app() -> FastAPI:
    """Construye la aplicación con el contrato de SPEC-003 (base /api/v1)."""
    settings = get_settings()
    configure_logging(settings.environment)

    # SEC-14 / DC-05: Swagger y openapi.json solo fuera de producción.
    docs_enabled = settings.environment == "dev"
    app = FastAPI(
        title="ContaVecinos API",
        version="0.1.0",
        docs_url="/api/v1/docs" if docs_enabled else None,
        redoc_url=None,
        openapi_url="/api/v1/openapi.json" if docs_enabled else None,
        lifespan=lifespan,
    )
    app.include_router(health_router, prefix="/api/v1")
    return app


# Sin instancia a nivel de módulo: la app se construye con el patrón factory
# (`uvicorn contavecinos.main:create_app --factory`), evitando efectos
# colaterales en el import (12-factor; facilita tests con entorno controlado).
