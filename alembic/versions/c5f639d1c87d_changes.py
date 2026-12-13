"""changes

Revision ID: c5f639d1c87d
Revises: 5e1fea3dd209
Create Date: 2026-12-13 21:51:18.307645

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa
from sqlalchemy.dialects import postgresql


# revision identifiers, used by Alembic.
revision: str = 'c5f639d1c87d'
down_revision: Union[str, Sequence[str], None] = '5e1fea3dd209'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None

profile_roles_enum = postgresql.ENUM(
    'student', 'admin', name='profile_roles'
)


def upgrade() -> None:
    """Upgrade schema."""
    profile_roles_enum.create(op.get_bind(), checkfirst=True)
    op.alter_column(
        'profiles',
        'role',
        existing_type=sa.VARCHAR(),
        type_=profile_roles_enum,
        postgresql_using='role::profile_roles',
        existing_nullable=False,
    )


def downgrade() -> None:
    """Downgrade schema."""
    op.alter_column(
        'profiles',
        'role',
        existing_type=profile_roles_enum,
        type_=sa.VARCHAR(),
        postgresql_using='role::text',
        existing_nullable=False,
    )
    profile_roles_enum.drop(op.get_bind(), checkfirst=True)
