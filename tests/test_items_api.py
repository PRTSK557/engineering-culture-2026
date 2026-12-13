"""Інтеграційні тести: запит у сервіс через TestClient і відповідь із нього."""

from fastapi.testclient import TestClient

from app.main import app
from app.storage import storage

client = TestClient(app)


def test_missing_item_returns_404():
    storage.clear()

    response = client.get("/items/999")

    assert response.status_code == 404


def test_empty_title_returns_422_and_nothing_is_stored():
    storage.clear()

    response = client.post("/items", json={"title": ""})

    assert response.status_code == 422
    assert client.get("/items").json() == []


def test_missing_title_returns_422():
    storage.clear()

    response = client.post("/items", json={"description": "без назви"})

    assert response.status_code == 422


def test_too_long_title_returns_422():
    storage.clear()

    response = client.post("/items", json={"title": "а" * 201})

    assert response.status_code == 422


def test_created_item_gets_defaults():
    storage.clear()

    created = client.post("/items", json={"title": "Концерт у парку"})

    assert created.status_code == 201
    body = created.json()
    assert body["status"] == "new"
    assert body["description"] == ""


def test_each_created_item_gets_its_own_id():
    storage.clear()

    first = client.post("/items", json={"title": "Перша подія"}).json()
    second = client.post("/items", json={"title": "Друга подія"}).json()

    assert first["id"] != second["id"]
    assert len(client.get("/items").json()) == 2
