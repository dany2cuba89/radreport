"""add_user_roles_study_states_digital_signatures

Revision ID: 4fbb61f5d450
Revises: 10276ee791b2
Create Date: 2026-12-13 22:37:21.924687

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa
from sqlalchemy.dialects import postgresql

# revision identifiers, used by Alembic.
revision: str = '4fbb61f5d450'
down_revision: Union[str, None] = '10276ee791b2'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    # Create new enum types
    op.execute("DROP TYPE IF EXISTS userrole CASCADE")
    op.execute("DROP TYPE IF EXISTS studystatus CASCADE")
    op.execute("DROP TYPE IF EXISTS signaturerole CASCADE")
    op.execute("CREATE TYPE userrole AS ENUM ('admin', 'especialista', 'residente', 'tecnico')")
    op.execute("CREATE TYPE studystatus AS ENUM ('borrador', 'dictado', 'en_revision', 'firmado', 'entregado')")
    op.execute("CREATE TYPE signaturerole AS ENUM ('autor', 'revisor')")

    # --- users table ---
    # Add role column (default to residente for existing users)
    op.add_column('users', sa.Column('role', postgresql.ENUM('admin', 'especialista', 'residente', 'tecnico', name='userrole'), nullable=False, server_default='residente'))
    op.add_column('users', sa.Column('certificate_pem', sa.Text(), nullable=True))
    op.add_column('users', sa.Column('pkcs12_path', sa.String(length=256), nullable=True))
    op.alter_column('users', 'role', server_default=None)

    # Update admin user to have admin role
    op.execute("UPDATE users SET role = 'admin' WHERE username = 'admin'")

    # --- studies table ---
    # Add status column first (current DB doesn't have it)
    op.add_column('studies', sa.Column('status', postgresql.ENUM('borrador', 'dictado', 'en_revision', 'firmado', 'entregado', name='studystatus'), nullable=False, server_default='borrador'))
    op.alter_column('studies', 'status', server_default=None)

    # Add new columns
    op.add_column('studies', sa.Column('author_id', postgresql.UUID(as_uuid=True), nullable=False, server_default='00000000-0000-0000-0000-000000000000'))
    op.add_column('studies', sa.Column('reviewer_id', postgresql.UUID(as_uuid=True), nullable=True))
    op.add_column('studies', sa.Column('author_signed_at', sa.DateTime(), nullable=True))
    op.add_column('studies', sa.Column('reviewer_signed_at', sa.DateTime(), nullable=True))

    # Update existing studies to point to admin user
    op.execute("UPDATE studies SET author_id = (SELECT id FROM users WHERE username = 'admin' LIMIT 1)")

    # Drop old FK and columns
    op.drop_constraint('studies_radiologist_id_fkey', 'studies', type_='foreignkey')
    op.drop_column('studies', 'radiologist_id')
    op.drop_column('studies', 'signed_at')

    # Add new FKs
    op.create_foreign_key('studies_author_id_fkey', 'studies', 'users', ['author_id'], ['id'])
    op.create_foreign_key('studies_reviewer_id_fkey', 'studies', 'users', ['reviewer_id'], ['id'])

    # Remove server_default from author_id
    op.alter_column('studies', 'author_id', server_default=None)

    # --- digital_signatures table ---
    op.add_column('digital_signatures', sa.Column('role', postgresql.ENUM('autor', 'revisor', name='signaturerole'), nullable=False, server_default='autor'))
    op.alter_column('digital_signatures', 'role', server_default=None)


def downgrade() -> None:
    # --- digital_signatures table ---
    op.drop_column('digital_signatures', 'role')

    # --- studies table ---
    # Re-add old columns
    op.add_column('studies', sa.Column('radiologist_id', postgresql.UUID(as_uuid=True), nullable=True))
    op.add_column('studies', sa.Column('signed_at', sa.DateTime(), nullable=True))

    # Drop new FKs
    op.drop_constraint('studies_author_id_fkey', 'studies', type_='foreignkey')
    op.drop_constraint('studies_reviewer_id_fkey', 'studies', type_='foreignkey')

    # Drop new columns
    op.drop_column('studies', 'author_id')
    op.drop_column('studies', 'reviewer_id')
    op.drop_column('studies', 'author_signed_at')
    op.drop_column('studies', 'reviewer_signed_at')
    op.drop_column('studies', 'status')

    # Re-add old FK
    op.create_foreign_key('studies_radiologist_id_fkey', 'studies', 'users', ['radiologist_id'], ['id'])

    # --- users table ---
    op.drop_column('users', 'certificate_pem')
    op.drop_column('users', 'pkcs12_path')
    op.drop_column('users', 'role')

    # Drop new enum types
    op.execute("DROP TYPE IF EXISTS userrole CASCADE")
    op.execute("DROP TYPE IF EXISTS studystatus CASCADE")
    op.execute("DROP TYPE IF EXISTS signaturerole CASCADE")