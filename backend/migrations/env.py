from alembic import context

from app.config import DatabaseSettings
from app.db import Base, database
from app.identity import models as identity  # noqa: F401
from app.materials import models as materials  # noqa: F401
from app.runtime import models as runtime  # noqa: F401

engine, _ = database(DatabaseSettings())
with engine.connect() as connection:
    context.configure(connection=connection, target_metadata=Base.metadata, include_schemas=True)
    with context.begin_transaction():
        context.run_migrations()
engine.dispose()
