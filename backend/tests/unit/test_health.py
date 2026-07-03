"""Tests de los endpoints de salud (OPS-19, SPEC-003 §11).

El caso feliz de /health/ready contra PostgreSQL real es el test de
integración de H0-T13; aquí se cubren todas las ramas con un engine stub.
"""

from collections.abc import Iterator
from types import TracebackType
from typing import Self

import pytest
from fastapi.testclient import TestClient
from sqlalchemy.exc import OperationalError

from contavecinos.core.config import get_settings
from contavecinos.core.migrations import get_head_revision
from contavecinos.main import create_app


class _ResultadoStub:
    def __init__(self, valor: str | int | None) -> None:
        self._valor = valor

    def scalar_one_or_none(self) -> str | int | None:
        return self._valor


class _ConexionStub:
    def __init__(self, revision: str | None, tabla_existe: bool) -> None:
        self._revision = revision
        self._tabla_existe = tabla_existe

    async def __aenter__(self) -> Self:
        return self

    async def __aexit__(
        self,
        exc_type: type[BaseException] | None,
        exc: BaseException | None,
        tb: TracebackType | None,
    ) -> bool:
        return False

    async def execute(self, sentencia: object) -> _ResultadoStub:
        if "alembic_version" in str(sentencia):
            if not self._tabla_existe:
                raise OperationalError("SELECT", {}, Exception("no existe alembic_version"))
            return _ResultadoStub(self._revision)
        return _ResultadoStub(1)


class _ConexionCaida:
    async def __aenter__(self) -> Self:
        raise ConnectionError("BD no disponible")

    async def __aexit__(
        self,
        exc_type: type[BaseException] | None,
        exc: BaseException | None,
        tb: TracebackType | None,
    ) -> bool:
        return False


class _EngineStub:
    def __init__(self, conexion: object) -> None:
        self._conexion = conexion

    def connect(self) -> object:
        return self._conexion


@pytest.fixture
def cliente() -> Iterator[TestClient]:
    with TestClient(create_app()) as cliente_http:
        yield cliente_http


def test_health_devuelve_200_sin_datos_sensibles(cliente: TestClient) -> None:
    respuesta = cliente.get("/api/v1/health")

    assert respuesta.status_code == 200
    assert respuesta.json() == {"status": "ok"}


def test_ready_200_con_bd_y_revision_al_dia(cliente: TestClient) -> None:
    head = get_head_revision()
    cliente.app.state.db_engine = _EngineStub(_ConexionStub(head, tabla_existe=True))  # type: ignore[attr-defined]

    respuesta = cliente.get("/api/v1/health/ready")

    assert respuesta.status_code == 200
    assert respuesta.json() == {"status": "ready", "database": "ok", "migrations": "ok"}


def test_ready_503_con_revision_desfasada(cliente: TestClient) -> None:
    cliente.app.state.db_engine = _EngineStub(  # type: ignore[attr-defined]
        _ConexionStub("otra-revision", tabla_existe=True)
    )

    respuesta = cliente.get("/api/v1/health/ready")

    assert respuesta.status_code == 503
    assert respuesta.json()["migrations"] == "pending"


def test_ready_503_sin_tabla_alembic(cliente: TestClient) -> None:
    cliente.app.state.db_engine = _EngineStub(_ConexionStub(None, tabla_existe=False))  # type: ignore[attr-defined]

    respuesta = cliente.get("/api/v1/health/ready")

    assert respuesta.status_code == 503
    assert respuesta.json() == {"status": "unavailable", "database": "ok", "migrations": "pending"}


def test_ready_503_con_bd_caida_sin_detalles_internos(cliente: TestClient) -> None:
    cliente.app.state.db_engine = _EngineStub(_ConexionCaida())  # type: ignore[attr-defined]

    respuesta = cliente.get("/api/v1/health/ready")

    assert respuesta.status_code == 503
    assert respuesta.json() == {"status": "unavailable", "database": "error"}


def test_swagger_activo_en_dev(cliente: TestClient) -> None:
    assert cliente.get("/api/v1/docs").status_code == 200


def test_swagger_desactivado_en_produccion(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("ENVIRONMENT", "prod")
    get_settings.cache_clear()

    with TestClient(create_app()) as cliente_prod:
        assert cliente_prod.get("/api/v1/docs").status_code == 404  # SEC-14
        assert cliente_prod.get("/api/v1/openapi.json").status_code == 404
