"""db init

Revision ID: 60127efda195
Revises: 
Create Date: 2026-11-04 22:42:21.835620

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision: str = '60127efda195'
down_revision: Union[str, Sequence[str], None] = None
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    """Erstellt die ersten Tabellen (noch mit deutschen Namen, werden in 11cd7e5120cc umbenannt)."""
    op.create_table(
        "stationen",
        sa.Column("uuid", sa.String(), nullable=False),
        sa.Column("name", sa.String(), nullable=False),
        sa.Column("mnw", sa.Float(), nullable=True),
        sa.Column("mhw", sa.Float(), nullable=True),
        sa.Column("col", sa.Integer(), nullable=False),
        sa.Column("row", sa.Integer(), nullable=False),
        sa.Column("is_hotspot", sa.Boolean(), nullable=False),
        sa.PrimaryKeyConstraint("uuid", name="stationen_pkey"),
    )
    op.create_table(
        "messungen",
        sa.Column("id", sa.BigInteger(), autoincrement=True, nullable=False),
        sa.Column("station_uuid", sa.String(), nullable=False),
        sa.Column("wasserstand", sa.Integer(), nullable=False),
        sa.Column("zeitstempel", sa.DateTime(timezone=True), nullable=False),
        sa.PrimaryKeyConstraint("id", name="messungen_pkey"),
        sa.ForeignKeyConstraint(["station_uuid"], ["stationen.uuid"], name="messungen_station_uuid_fkey"),
        sa.UniqueConstraint("station_uuid", "zeitstempel", name="uq_station_zeit"),
    )
    op.create_table(
        "users",
        sa.Column("id", sa.BigInteger(), autoincrement=True, nullable=False),
        sa.Column("email", sa.String(), nullable=False),
        sa.Column("station_name", sa.String(), nullable=False),
        sa.Column("schwellenwert", sa.String(), nullable=False),
        sa.PrimaryKeyConstraint("id"),
    )


def downgrade() -> None:
    """Loescht alle Tabellen wieder."""
    op.drop_table("users")
    op.drop_table("messungen")
    op.drop_table("stationen")
