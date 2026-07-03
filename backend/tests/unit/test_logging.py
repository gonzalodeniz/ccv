"""Tests del logging JSON estructurado (OPS-17)."""

import json
import logging

import pytest

from contavecinos.core.logging import JsonFormatter, configure_logging


def _registro(mensaje: str, nivel: int = logging.INFO) -> logging.LogRecord:
    return logging.LogRecord(
        name="prueba", level=nivel, pathname=__file__, lineno=1, msg=mensaje, args=(), exc_info=None
    )


def test_formatter_produce_json_con_campos_obligatorios() -> None:
    salida = JsonFormatter().format(_registro("hola"))

    datos = json.loads(salida)
    assert datos["message"] == "hola"
    assert datos["level"] == "INFO"
    assert datos["logger"] == "prueba"
    assert "ts" in datos


def test_formatter_incluye_la_excepcion() -> None:
    try:
        raise ValueError("boom")
    except ValueError:
        import sys

        registro = _registro("fallo", logging.ERROR)
        registro.exc_info = sys.exc_info()

    datos = json.loads(JsonFormatter().format(registro))
    assert "ValueError: boom" in datos["exception"]


def test_configure_logging_emite_json_por_stdout(capsys: pytest.CaptureFixture[str]) -> None:
    configure_logging("dev")
    logging.getLogger("modulo.prueba").info("mensaje de prueba")

    linea = capsys.readouterr().out.strip().splitlines()[-1]
    datos = json.loads(linea)
    assert datos["message"] == "mensaje de prueba"
    assert datos["logger"] == "modulo.prueba"


def test_nivel_info_en_produccion_y_debug_en_desarrollo() -> None:
    configure_logging("prod")
    assert logging.getLogger().level == logging.INFO

    configure_logging("dev")
    assert logging.getLogger().level == logging.DEBUG


def test_loggers_de_uvicorn_propagan_al_raiz() -> None:
    configure_logging("prod")

    for nombre in ("uvicorn", "uvicorn.error", "uvicorn.access"):
        logger = logging.getLogger(nombre)
        assert logger.handlers == []
        assert logger.propagate is True
