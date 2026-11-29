"""Add artifact-reference metadata without modifying run data or external files."""

from alembic import op
import sqlalchemy as sa

revision = "0002_artifacts"
down_revision = "0001_initial"
branch_labels = None
depends_on = None


def upgrade() -> None:
    """Keep prior rows readable with an empty artifact-reference collection."""
    op.add_column(
        "runs",
        sa.Column(
            "artifacts", sa.JSON(), nullable=False, server_default=sa.text("'[]'")
        ),
    )


def downgrade() -> None:
    """Drop reference metadata only; never delete external artifact content."""
    op.drop_column("runs", "artifacts")
