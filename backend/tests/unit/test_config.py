"""Tests de la configuración 12-factor (SPEC-007 §6, SEC-18)."""

import pytest
from pydantic import ValidationError

from contavecinos.core.config import Settings, get_settings


def test_lee_variables_del_entorno() -> None:
    settings = get_settings()

    assert settings.environment == "dev"
    assert settings.database_url.get_secret_value().startswith("postgresql+asyncpg://")
    assert settings.session_ttl_minutes == 30  # SEC-06
    assert settings.rate_limit_global_per_minute == 100  # SEC-15
    assert settings.rate_limit_login_per_minute == 10  # SEC-04


def test_secretos_no_se_exponen_en_repr() -> None:
    settings = get_settings()

    representacion = repr(settings)
    assert "secreto-de-test" not in representacion
    assert "passphrase-de-test" not in representacion


def test_falla_al_arrancar_si_falta_un_secreto(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.delenv("SECRET_KEY")

    with pytest.raises(ValidationError):
        Settings(_env_file=None)  # type: ignore[call-arg]  # kwargs llegan del entorno


def test_entorno_invalido_rechazado(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("ENVIRONMENT", "staging")

    with pytest.raises(ValidationError):
        Settings(_env_file=None)  # type: ignore[call-arg]  # kwargs llegan del entorno


def test_get_settings_devuelve_instancia_cacheada() -> None:
    assert get_settings() is get_settings()
