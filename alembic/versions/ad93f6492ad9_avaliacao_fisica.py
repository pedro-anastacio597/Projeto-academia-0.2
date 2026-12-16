"""avaliacao fisica

Revision ID: ad93f6492ad9
Revises:
Create Date: 2026-11-25 17:09:27.272519
"""

from typing import Sequence, Union

from alembic import op


# Identificadores da revisão
revision: str = "ad93f6492ad9"
down_revision: Union[str, Sequence[str], None] = None
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    """Adiciona as chaves estrangeiras da tabela de associação."""

    with op.batch_alter_table("avaliacaofisica_problemafisico") as batch_op:
        batch_op.create_foreign_key(
            "fk_avaliacao_problema_avaliacao",
            "avaliacaofisica",
            ["id_avaliacaofisica"],
            ["id"],
        )

        batch_op.create_foreign_key(
            "fk_avaliacao_problema_problema",
            "problemafiscio",
            ["problemafisico"],
            ["id"],
        )


def downgrade() -> None:
    """Remove as chaves estrangeiras adicionadas no upgrade."""

    with op.batch_alter_table("avaliacaofisica_problemafisico") as batch_op:
        batch_op.drop_constraint(
            "fk_avaliacao_problema_problema",
            type_="foreignkey",
        )

        batch_op.drop_constraint(
            "fk_avaliacao_problema_avaliacao",
            type_="foreignkey",
        )