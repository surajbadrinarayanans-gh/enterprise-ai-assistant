from fastapi.testclient import TestClient

# from pytest import MonkeyPatch
from main import app

client = TestClient(app)

# monkeypatch = MonkeyPatch()


def test_main():
    response = client.get("/")
    assert response.status_code == 200
    assert response.json() == {"message": "Hello World"}


def test_health():
    response = client.get("/healthz")
    assert response.status_code == 200
    assert response.json() == {"status": "ok"}


def test_version(monkeypatch):
    monkeypatch.setenv("APP_VERSION", "1.0.0")
    response = client.get("/version")
    assert response.status_code == 200
    assert response.json() == {"version": "1.0.0"}
