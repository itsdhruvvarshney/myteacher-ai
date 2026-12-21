from sqlalchemy import create_engine
from sqlalchemy.orm import DeclarativeBase, sessionmaker

from app.config import DatabaseSettings


class Base(DeclarativeBase):
    pass


def database(settings: DatabaseSettings):
    engine = create_engine(
        settings.database_url.get_secret_value(),
        pool_pre_ping=True,
        connect_args={"connect_timeout": 5},
        hide_parameters=True,
    )
    return engine, sessionmaker(engine, expire_on_commit=False)
