
"""Atualiza matricula

Revision ID: 97b84b42bd3f
Revises: a971c984e3b3
"""

from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


revision: str = '97b84b42bd3f'
down_revision: Union[str, Sequence[str], None] = 'a971c984e3b3'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    # Exclui todas as matrículas antigas.
    op.execute("DELETE FROM matricula")

    # A coluna já existe. Não devemos adicioná-la novamente.
    # Vamos apenas torná-la obrigatória.
    with op.batch_alter_table("matricula") as batch_op:
        batch_op.alter_column(
            "data_pagamento_estipulado",
            existing_type=sa.Date(),
            nullable=False
        )


def downgrade() -> None:
    # Volta a permitir valores nulos.
    with op.batch_alter_table("matricula") as batch_op:
        batch_op.alter_column(
            "data_pagamento_estipulado",
            existing_type=sa.Date(),
            nullable=True
        )