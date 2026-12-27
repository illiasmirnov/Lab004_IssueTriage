import pytest
from fastapi.testclient import TestClient

from app.main import create_app


@pytest.fixture
def client(tmp_path):
    with TestClient(create_app(tmp_path / "local.db")) as client:
        yield client


@pytest.fixture
def issue(client):
    return client.post("/issues", json={"title": "Save button"}).json()
