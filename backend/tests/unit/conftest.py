"""Fixtures de los tests unitarios (H0-T11).

Fijan un entorno 12-factor mínimo y limpian la caché de settings para que
cada test parta de configuración fresca (TST-06 aplicado a unitarios).
"""

from collections.abc import Iterator

import pytest

from contavecinos.core.config import get_settings


@pytest.fixture(autouse=True)
def entorno_minimo(monkeypatch: pytest.MonkeyPatch) -> Iterator[None]:
    monkeypatch.setenv("DATABASE_URL", "postgresql+asyncpg://test:test@localhost:59999/test")
    monkeypatch.setenv("SECRET_KEY", "secreto-de-test")
    monkeypatch.setenv("ENCRYPTION_KEY", "clave-de-test")
    monkeypatch.setenv("BACKUP_PASSPHRASE", "passphrase-de-test")
    monkeypatch.setenv("ENVIRONMENT", "dev")
    get_settings.cache_clear()
    yield
    get_settings.cache_clear()
