"""Run packaged migrations using the explicitly supplied engine connection."""

from alembic import context
from sqlalchemy import engine_from_config, pool

from app.persistence.models import Base


def run_migrations() -> None:
    """Apply revisions within the caller's transaction or explicit CLI URL."""
    supplied = context.config.attributes.get("connection")
    if supplied is not None:
        context.configure(
            connection=supplied, target_metadata=Base.metadata, compare_type=True
        )
        with context.begin_transaction():
            context.run_migrations()
        return
    engine = engine_from_config(
        context.config.get_section(context.config.config_ini_section) or {},
        prefix="sqlalchemy.",
        poolclass=pool.NullPool,
    )
    with engine.connect() as connection:
        context.configure(connection=connection, target_metadata=Base.metadata)
        with context.begin_transaction():
            context.run_migrations()


run_migrations()
