"""Migración inicial vacía (H0-T04).

Sin tablas de negocio: el DDL de SPEC-002 llega en el hito H1. Esta revisión
solo establece la línea base para que exista `alembic_version` y
/health/ready pueda comparar la revisión aplicada con head (OPS-19, DC-06).
"""

from collections.abc import Sequence

revision: str = "0001"
down_revision: str | None = None
branch_labels: Sequence[str] | None = None
depends_on: Sequence[str] | None = None


def upgrade() -> None:
    pass


def downgrade() -> None:
    pass
