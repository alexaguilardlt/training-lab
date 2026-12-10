from unittest.mock import Mock

import pytest
from fastapi.testclient import TestClient

from app.config import settings
from app.database import get_db
from app.main import app

SECRET = "test-sync-secret"


class FakeQuery:
    def __init__(self, accounts):
        self.accounts = accounts

    def all(self):
        return self.accounts


class FakeSession:
    def __init__(self, accounts):
        self.accounts = accounts

    def query(self, *_):
        return FakeQuery(self.accounts)


@pytest.fixture
def sync_mock(monkeypatch):
    # No real Strava calls or database: two fake accounts, 3 new activities each.
    mock = Mock(return_value=3)
    monkeypatch.setattr("app.routers.activities.sync_activities", mock)
    monkeypatch.setattr(settings, "sync_secret", SECRET)
    app.dependency_overrides[get_db] = lambda: FakeSession(["account-1", "account-2"])
    yield mock
    app.dependency_overrides.pop(get_db, None)


@pytest.fixture
def client():
    return TestClient(app)


def test_sync_without_header_returns_401(client, sync_mock):
    response = client.post("/strava/sync")

    assert response.status_code == 401
    assert response.headers["www-authenticate"] == "Bearer"
    sync_mock.assert_not_called()


def test_sync_with_wrong_secret_returns_401(client, sync_mock):
    response = client.post("/strava/sync", headers={"Authorization": "Bearer wrong"})

    assert response.status_code == 401
    sync_mock.assert_not_called()


def test_sync_with_non_bearer_scheme_returns_401(client, sync_mock):
    response = client.post("/strava/sync", headers={"Authorization": f"Basic {SECRET}"})

    assert response.status_code == 401
    sync_mock.assert_not_called()


def test_sync_with_non_ascii_token_returns_401_not_500(client, sync_mock):
    response = client.post(
        "/strava/sync", headers={"Authorization": "Bearer ñ".encode()}
    )

    assert response.status_code == 401
    sync_mock.assert_not_called()


def test_sync_returns_401_when_secret_not_configured(client, sync_mock, monkeypatch):
    monkeypatch.setattr(settings, "sync_secret", None)

    response = client.post("/strava/sync", headers={"Authorization": "Bearer anything"})

    assert response.status_code == 401
    sync_mock.assert_not_called()


def test_sync_with_correct_secret_runs_sync(client, sync_mock):
    response = client.post(
        "/strava/sync", headers={"Authorization": f"Bearer {SECRET}"}
    )

    assert response.status_code == 200
    assert response.json() == {"cuentas_sinc": 2, "actividades_nuevas": 6}
    assert sync_mock.call_count == 2


def test_read_endpoints_stay_public(client):
    assert client.get("/health").status_code == 200
