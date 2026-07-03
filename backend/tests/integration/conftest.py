"""Fixtures de integración (H0-T13; TST-05, TST-06).

PostgreSQL 16 real y efímero vía testcontainers — nunca SQLite (TST-05):
los `numeric`, `citext` e índices parciales de SPEC-002 deben probarse tal
cual. La fixture `conexion_bd` abre una transacción con rollback por test
(TST-06); H1 la ampliará con el esquema y las factories.
"""

from collections.abc import AsyncIterator, Iterator

import pytest
from sqlalchemy.ext.asyncio import AsyncConnection, create_async_engine
from testcontainers.postgres import PostgresContainer

from contavecinos.core.config import get_settings


@pytest.fixture(scope="session")
def postgres_url() -> Iterator[str]:
    """PostgreSQL 16 efímero compartido por la sesión de tests."""
    with PostgresContainer("postgres:16-alpine", driver="asyncpg") as contenedor:
        yield contenedor.get_connection_url()


@pytest.fixture(autouse=True)
def entorno_integracion(postgres_url: str, monkeypatch: pytest.MonkeyPatch) -> Iterator[None]:
    monkeypatch.setenv("DATABASE_URL", postgres_url)
    monkeypatch.setenv("SECRET_KEY", "secreto-de-integracion")
    monkeypatch.setenv("ENCRYPTION_KEY", "clave-de-integracion")
    monkeypatch.setenv("BACKUP_PASSPHRASE", "passphrase-de-integracion")
    monkeypatch.setenv("ENVIRONMENT", "dev")
    get_settings.cache_clear()
    yield
    get_settings.cache_clear()


@pytest.fixture
async def conexion_bd(postgres_url: str) -> AsyncIterator[AsyncConnection]:
    """Conexión dentro de una transacción que SIEMPRE se revierte (TST-06)."""
    engine = create_async_engine(postgres_url)
    async with engine.connect() as conexion:
        transaccion = await conexion.begin()
        yield conexion
        await transaccion.rollback()
    await engine.dispose()
