"""Configuración 12-factor (SPEC-007 §6).

Los secretos no tienen valor por defecto: la aplicación falla al arrancar si
faltan, en lugar de arrancar con valores inseguros (SEC-18). Los valores por
defecto restantes provienen de SPEC-005 (SEC-04, SEC-06, SEC-15).
"""

from functools import lru_cache
from typing import Literal

from pydantic import SecretStr
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """Variables de entorno del backend (catálogo en SPEC-007 §6)."""

    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

    database_url: SecretStr
    secret_key: SecretStr
    encryption_key: SecretStr
    backup_passphrase: SecretStr
    environment: Literal["dev", "prod"] = "dev"
    allowed_hosts: str = "localhost"
    session_ttl_minutes: int = 30  # SEC-06: 30 min de inactividad
    rate_limit_global_per_minute: int = 100  # SEC-15
    rate_limit_login_per_minute: int = 10  # SEC-04
    smtp_host: str | None = None  # opcional (SPEC-007 §6)
    smtp_port: int = 587
    smtp_user: str | None = None
    smtp_password: SecretStr | None = None
    smtp_from: str | None = None
    otel_exporter_otlp_endpoint: str | None = None  # opcional (OPS-18)


@lru_cache
def get_settings() -> Settings:
    """Instancia única de configuración, cacheada para todo el proceso."""
    # Los campos requeridos llegan del entorno en runtime (pydantic-settings);
    # mypy no puede saberlo y exige kwargs. Si faltan, ValidationError al arrancar.
    return Settings()  # type: ignore[call-arg]

# Error deliberado para verificar la puerta de lint del CI (H0-T15):
import os  
