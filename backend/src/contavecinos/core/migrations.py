"""Lectura de la revisión head del árbol de migraciones (OPS-19).

El directorio `migrations/` vive en la raíz del backend (SPEC-007 §2) y el
proceso debe arrancar desde ahí (en el contenedor, el WORKDIR — DC-06).
"""

from functools import lru_cache
from pathlib import Path

from alembic.script import ScriptDirectory

_MIGRATIONS_DIR = Path("migrations")


@lru_cache
def get_head_revision() -> str | None:
    """Revisión head según los ficheros de migraciones (cacheada: no cambia en caliente)."""
    return ScriptDirectory(str(_MIGRATIONS_DIR)).get_current_head()
