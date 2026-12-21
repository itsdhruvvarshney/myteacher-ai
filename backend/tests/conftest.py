import os
from uuid import uuid4

import pytest
from alembic import command
from alembic.config import Config
from fastapi.testclient import TestClient
from sqlalchemy import create_engine, text
from sqlalchemy.engine import make_url

from app.config import Settings
from app.dev_roles import grant_access
from app.main import create_app


@pytest.fixture(scope="session")
def app():
    settings = Settings()
    if settings.environment == "production" or not settings.oidc_issuer.startswith("http://localhost:"):
        pytest.fail("Use the local Compose development realm")
    url = make_url(settings.database_url.get_secret_value())
    name = "test_" + uuid4().hex
    admin = create_engine(url, isolation_level="AUTOCOMMIT")
    with admin.connect() as conn:
        conn.execute(text(f"CREATE DATABASE {name}"))
        try:
            with pytest.MonkeyPatch.context() as env:
                env.setenv("DATABASE_URL", url.set(database=name).render_as_string(hide_password=False))
                migration = Config("alembic.ini")
                # This UUID database was just created by this fixture. No existing schema is downgraded.
                command.upgrade(migration, "head")
                command.downgrade(migration, "base")
                command.upgrade(migration, "head")
                command.check(migration)
                temp = create_engine(url.set(database=name))
                with temp.begin() as db:
                    grant_access(db)
                temp.dispose()
                yield create_app(Settings(environment="test", auth_requests_per_minute=100))
        finally:
            conn.execute(text(f"DROP DATABASE {name} WITH (FORCE)"))
    admin.dispose()


@pytest.fixture
def client(app):
    url = make_url(app.state.settings.database_url.get_secret_value())
    restricted = url.set(username="teacher_api", password=os.environ["API_DB_PASSWORD"])
    web = create_app(
        Settings(environment="test", database_url=restricted.render_as_string(hide_password=False))
    )
    with TestClient(
        web, headers={"Origin": app.state.settings.frontend_origin}, follow_redirects=False
    ) as client:
        yield client
