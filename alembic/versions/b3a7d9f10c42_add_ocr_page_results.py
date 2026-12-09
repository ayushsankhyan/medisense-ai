"""add page-level OCR/native text extraction results

Revision ID: b3a7d9f10c42
Revises: af2941210cb1
Create Date: 2026-12-09
"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa
from sqlalchemy.dialects import postgresql

revision: str = "b3a7d9f10c42"
down_revision: Union[str, Sequence[str], None] = "cccf36c9bae4"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.add_column(
        "ocr_results",
        sa.Column("page_results", postgresql.JSONB(astext_type=sa.Text()), nullable=True),
    )


def downgrade() -> None:
    op.drop_column("ocr_results", "page_results")
