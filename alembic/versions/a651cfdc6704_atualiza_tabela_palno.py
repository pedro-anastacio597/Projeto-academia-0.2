
"""Atualiza tabela plano

Revision ID: a651cfdc6704
Revises: 97b84b42bd3f
Create Date: 2026-12-11 08:11:46.560739
"""
from typing import Sequence, Union
import unicodedata

from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision: str = 'a651cfdc6704'
down_revision: Union[str, Sequence[str], None] = '97b84b42bd3f'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def Normalizar(texto):
    texto = str(texto).strip().lower()
    return ''.join(
        caractere for caractere in unicodedata.normalize('NFD', texto)
        if unicodedata.category(caractere) != 'Mn'
    )


def upgrade() -> None:
    conexao = op.get_bind()

    # Conversão das durações antigas para dias
    conversoes = {
    "1 semana": 7,
    "1 mes": 30,
    "1 mes e 15 dias": 45,
    "2 meses": 60,
    "3 meses": 90,
    "7 dias": 7,
    "30 dias": 30,
    "45 dias": 45,
    "60 dias": 60,
    "90 dias": 90
    }

    valores = conexao.execute(
        sa.text("SELECT DISTINCT duracao FROM plano")
    ).scalars().all()

    for valor in valores:
        if valor is None:
            raise ValueError("Duração não pode ser nula")

        try:
            novo_valor = int(valor)
        except (ValueError, TypeError):
            chave = Normalizar(valor)

            if chave not in conversoes:
                raise ValueError(f"Duração não mapeada: {valor}")

            novo_valor = conversoes[chave]

        conexao.execute(
            sa.text("UPDATE plano SET duracao = :novo WHERE duracao = :antigo"),
            {"novo": novo_valor, "antigo": valor}
        )

    # Alteração da coluna para Integer no SQLite
    with op.batch_alter_table("plano") as batch_op:
        batch_op.alter_column(
            "duracao",
            existing_type=sa.String(),
            type_=sa.Integer(),
            nullable=False
        )


def downgrade() -> None:
    conexao = op.get_bind()

    # Retorna os números para textos representando dias
    valores = conexao.execute(
        sa.text("SELECT DISTINCT duracao FROM plano")
    ).scalars().all()

    for valor in valores:
        if valor is not None:
            conexao.execute(
                sa.text(
                    "UPDATE plano SET duracao = :novo "
                    "WHERE duracao = :antigo"
                ),
                {
                    "novo": f"{valor} dias",
                    "antigo": valor
                }
            )

    # Retorna a coluna para String
    with op.batch_alter_table("plano") as batch_op:
        batch_op.alter_column(
            "duracao",
            existing_type=sa.Integer(),
            type_=sa.String(),
            nullable=True
        )
