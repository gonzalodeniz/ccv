"""${message}

Revisión: ${up_revision}
Anterior: ${down_revision | comma,n}
Fecha: ${create_date}
"""
from collections.abc import Sequence

${imports if imports else "from alembic import op  # noqa: F401"}

revision: str = ${repr(up_revision)}
down_revision: str | None = ${repr(down_revision)}
branch_labels: Sequence[str] | None = ${repr(branch_labels)}
depends_on: Sequence[str] | None = ${repr(depends_on)}


def upgrade() -> None:
    ${upgrades if upgrades else "pass"}


def downgrade() -> None:
    ${downgrades if downgrades else "pass"}
