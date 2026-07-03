"""Verifica la infraestructura de fixtures de integración (TST-06).

El resultado es independiente del orden: la tabla creada dentro de la
transacción de `conexion_bd` jamás se persiste, se ejecute lo que se ejecute
antes o después.
"""

from sqlalchemy import text
from sqlalchemy.ext.asyncio import AsyncConnection, create_async_engine


async def test_los_cambios_son_visibles_dentro_de_la_transaccion(
    conexion_bd: AsyncConnection,
) -> None:
    await conexion_bd.execute(text("CREATE TABLE prueba_rollback (id integer)"))
    await conexion_bd.execute(text("INSERT INTO prueba_rollback VALUES (1)"))

    resultado = await conexion_bd.execute(text("SELECT count(*) FROM prueba_rollback"))
    assert resultado.scalar_one() == 1


async def test_el_rollback_impide_que_nada_persista(postgres_url: str) -> None:
    engine = create_async_engine(postgres_url)
    async with engine.connect() as conexion:
        resultado = await conexion.execute(text("SELECT to_regclass('prueba_rollback')"))
        assert resultado.scalar_one_or_none() is None
    await engine.dispose()
