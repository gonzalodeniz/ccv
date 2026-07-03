"""Entorno de migraciones Alembic — async con asyncpg (SPEC-007 §1, PERF-12).

La URL de la BD proviene de la configuración de la aplicación (SPEC-007 §6);
nunca de alembic.ini (SEC-18). Los logs salen en JSON como el resto del
proceso (OPS-17).
"""

import asyncio

from alembic import context
from sqlalchemy import pool
from sqlalchemy.engine import Connection
from sqlalchemy.ext.asyncio import async_engine_from_config

from contavecinos.core.config import get_settings
from contavecinos.core.logging import configure_logging

configure_logging(get_settings().environment)

# H1 poblará esta metadata con los modelos de SPEC-002 (autogenerate).
target_metadata = None


def _database_url() -> str:
    return get_settings().database_url.get_secret_value()


def run_migrations_offline() -> None:
    """Modo offline: emite el SQL sin conectar a la BD."""
    context.configure(
        url=_database_url(),
        literal_binds=True,
        dialect_opts={"paramstyle": "named"},
    )
    with context.begin_transaction():
        context.run_migrations()


def do_run_migrations(connection: Connection) -> None:
    context.configure(connection=connection, target_metadata=target_metadata)
    with context.begin_transaction():
        context.run_migrations()


async def run_async_migrations() -> None:
    connectable = async_engine_from_config(
        {"sqlalchemy.url": _database_url()},
        prefix="sqlalchemy.",
        poolclass=pool.NullPool,
    )
    async with connectable.connect() as connection:
        await connection.run_sync(do_run_migrations)
    await connectable.dispose()


def run_migrations_online() -> None:
    """Modo online: aplica las migraciones con el engine async."""
    asyncio.run(run_async_migrations())


if context.is_offline_mode():
    run_migrations_offline()
else:
    run_migrations_online()
