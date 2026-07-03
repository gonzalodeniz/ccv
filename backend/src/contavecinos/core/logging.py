"""Logging JSON estructurado a stdout (OPS-17).

Nivel INFO en producción; nunca se registran datos sensibles (contraseñas,
tokens, cookies) — regla OPS-17, verificada en revisión y tests (H0-T11).
"""

import json
import logging
import sys
from datetime import UTC, datetime
from typing import Literal


class JsonFormatter(logging.Formatter):
    """Serializa cada registro como una línea JSON."""

    def format(self, record: logging.LogRecord) -> str:
        payload: dict[str, object] = {
            "ts": datetime.now(UTC).isoformat(),
            "level": record.levelname,
            "logger": record.name,
            "message": record.getMessage(),
        }
        if record.exc_info:
            payload["exception"] = self.formatException(record.exc_info)
        return json.dumps(payload, ensure_ascii=False)


def configure_logging(environment: Literal["dev", "prod"]) -> None:
    """Configura el logger raíz con salida JSON por stdout.

    Los loggers de uvicorn se redirigen al raíz para que toda la salida del
    proceso comparta el mismo formato estructurado.
    """
    handler = logging.StreamHandler(sys.stdout)
    handler.setFormatter(JsonFormatter())

    root = logging.getLogger()
    root.handlers = [handler]
    root.setLevel(logging.INFO if environment == "prod" else logging.DEBUG)

    for name in ("uvicorn", "uvicorn.error", "uvicorn.access"):
        logger = logging.getLogger(name)
        logger.handlers = []
        logger.propagate = True
