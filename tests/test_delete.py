from fastapi.testclient import TestClient

from app.main import app
from app.storage import storage

client = TestClient(app)


def _create(title: str = "Концерт у парку") -> int:
    return client.post("/items", json={"title": title}).json()["id"]


def test_delete_returns_204_and_item_is_gone():
    storage.clear()
    item_id = _create()

    response = client.delete(f"/items/{item_id}")

    assert response.status_code == 204
    assert client.get(f"/items/{item_id}").status_code == 404
    assert client.get("/items").json() == []


def test_delete_twice_returns_404():
    storage.clear()
    item_id = _create()
    client.delete(f"/items/{item_id}")

    assert client.delete(f"/items/{item_id}").status_code == 404


def test_delete_keeps_other_items():
    storage.clear()
    first = _create("Лекція")
    second = _create("Майстер-клас")

    client.delete(f"/items/{first}")

    assert [item["id"] for item in client.get("/items").json()] == [second]
