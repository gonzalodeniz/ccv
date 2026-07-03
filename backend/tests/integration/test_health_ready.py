"""Test de humo de integración (H0-T13, OPS-19).

Contra PostgreSQL real: /health/ready devuelve 503 antes de migrar,
200 tras `alembic upgrade head` y 503 de nuevo tras `downgrade base`.
"""

from alembic import command
from alembic.config import Config
from fastapi.testclient import TestClient

from contavecinos.main import create_app


def _estado_ready() -> tuple[int, dict[str, str]]:
    with TestClient(create_app()) as cliente:
        respuesta = cliente.get("/api/v1/health/ready")
        cuerpo: dict[str, str] = respuesta.json()
        return respuesta.status_code, cuerpo


def test_ready_refleja_el_ciclo_de_migraciones() -> None:
    configuracion = Config("alembic.ini")

    # BD viva pero sin migrar: 503 con migraciones pendientes.
    estado, cuerpo = _estado_ready()
    assert estado == 503
    assert cuerpo == {"status": "unavailable", "database": "ok", "migrations": "pending"}

    # Tras migrar: 200 y todo ok.
    command.upgrade(configuracion, "head")
    estado, cuerpo = _estado_ready()
    assert estado == 200
    assert cuerpo == {"status": "ready", "database": "ok", "migrations": "ok"}

    # El downgrade funcional devuelve la BD a base: 503 de nuevo.
    command.downgrade(configuracion, "base")
    estado, cuerpo = _estado_ready()
    assert estado == 503
    assert cuerpo["migrations"] == "pending"
