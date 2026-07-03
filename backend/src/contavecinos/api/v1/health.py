"""Endpoints de salud (OPS-19, SPEC-003 §11).

- /health: liveness, público, sin datos sensibles.
- /health/ready: readiness — BD accesible y revisión Alembic al día.
"""

import logging

from fastapi import APIRouter, Request
from fastapi.responses import JSONResponse
from sqlalchemy import text
from sqlalchemy.exc import SQLAlchemyError
from sqlalchemy.ext.asyncio import AsyncEngine

from contavecinos.core.migrations import get_head_revision

router = APIRouter(tags=["health"])
logger = logging.getLogger(__name__)


@router.get("/health")
async def health() -> dict[str, str]:
    """Liveness: el proceso atiende peticiones."""
    return {"status": "ok"}


@router.get("/health/ready")
async def health_ready(request: Request) -> JSONResponse:
    """Readiness: 200 solo si la BD responde y las migraciones están al día."""
    engine: AsyncEngine = request.app.state.db_engine
    try:
        async with engine.connect() as conn:
            await conn.execute(text("SELECT 1"))
    except Exception:
        # Sin detalles internos en la respuesta (SEC-14); el detalle va al log.
        logger.warning("readiness: base de datos no disponible", exc_info=True)
        return JSONResponse(
            status_code=503,
            content={"status": "unavailable", "database": "error"},
        )

    current: str | None = None
    try:
        async with engine.connect() as conn:
            result = await conn.execute(text("SELECT version_num FROM alembic_version"))
            current = result.scalar_one_or_none()
    except SQLAlchemyError:
        # Tabla alembic_version inexistente: BD viva pero nunca migrada.
        current = None

    head = get_head_revision()
    if current is None or current != head:
        logger.warning("readiness: migraciones pendientes (aplicada=%s, head=%s)", current, head)
        return JSONResponse(
            status_code=503,
            content={"status": "unavailable", "database": "ok", "migrations": "pending"},
        )

    return JSONResponse(
        status_code=200,
        content={"status": "ready", "database": "ok", "migrations": "ok"},
    )
