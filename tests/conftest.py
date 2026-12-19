import pytest
from alembic import command
from alembic.config import Config
from fastapi.testclient import TestClient
from sqlalchemy.ext.asyncio import async_sessionmaker

from app import database
from main import app


@pytest.fixture
def client(tmp_path, monkeypatch):
    monkeypatch.setenv("BOTTY_DB", str(tmp_path / "test.db"))
    command.upgrade(Config(str(database.ROOT / "alembic.ini")), "head")
    engine = database.make_engine()
    sessions = async_sessionmaker(engine, expire_on_commit=False)
    monkeypatch.setattr(database, "engine", engine)
    monkeypatch.setattr(database, "SessionFactory", sessions)
    with TestClient(app) as browser:
        yield browser


@pytest.fixture
def credentials():
    return {"username": "student", "password": "test-pass-123"}


@pytest.fixture
def signed_in(client, credentials):
    assert client.post("/auth/register", json=credentials).status_code == 201
    assert client.post("/auth/login", json=credentials).status_code == 200
    return client
