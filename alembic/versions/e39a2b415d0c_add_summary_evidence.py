"""Persist verified supporting excerpts for report summaries."""
from alembic import op
import sqlalchemy as sa
from sqlalchemy.dialects import postgresql

revision = "e39a2b415d0c"
down_revision = "d8b4a31f09c2"
branch_labels = None
depends_on = None


def upgrade():
    op.add_column("ai_analyses", sa.Column("supporting_excerpts", postgresql.JSONB(), nullable=True))


def downgrade():
    op.drop_column("ai_analyses", "supporting_excerpts")
