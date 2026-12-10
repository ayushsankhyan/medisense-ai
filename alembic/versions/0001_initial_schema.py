"""Keep the former draft bootstrap stamp compatible with the original schema."""

revision = "0001_initial_schema"
down_revision = "a5185bcfcdf4"
branch_labels = None
depends_on = None


def upgrade() -> None:
    # Both revisions describe the same users and reports schema.
    pass


def downgrade() -> None:
    pass
