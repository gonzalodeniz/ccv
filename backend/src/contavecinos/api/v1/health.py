"""Endpoints de salud (OPS-19, SPEC-003 §11).

- /health: liveness, público, sin datos sensibles.
- /health/ready: readiness — BD accesible y migraciones al día. La
  comprobación de la revisión Alembic se completa en H0-T04; hasta entonces
  solo se verifica la conectividad con la BD.
"""

import logging

from fastapi import APIRouter, Request
from fastapi.responses import JSONResponse
from sqlalchemy import text
from sqlalchemy.ext.asyncio import AsyncEngine

router = APIRouter(tags=["health"])
logger = logging.getLogger(__name__)


@router.get("/health")
async def health() -> dict[str, str]:
    """Liveness: el proceso atiende peticiones."""
    return {"status": "ok"}


@router.get("/health/ready")
async def health_ready(request: Request) -> JSONResponse:
    """Readiness: 200 solo si la BD responde; 503 en caso contrario."""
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
    return JSONResponse(status_code=200, content={"status": "ready", "database": "ok"})
