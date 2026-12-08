from fastapi.testclient import TestClient

from app.main import app
from app.storage import storage

client = TestClient(app)


def _create() -> dict:
    payload = {"title": "Концерт у парку", "description": "Біля фонтану"}
    return client.post("/items", json=payload).json()


def test_patch_changes_only_given_fields():
    storage.clear()
    item = _create()

    response = client.patch(f"/items/{item['id']}", json={"status": "in_progress"})

    assert response.status_code == 200
    body = response.json()
    assert body["status"] == "in_progress"
    assert body["title"] == "Концерт у парку"
    assert body["description"] == "Біля фонтану"
    assert body["created_at"] == item["created_at"]
    assert client.get(f"/items/{item['id']}").json()["status"] == "in_progress"


def test_patch_can_change_title_and_description():
    storage.clear()
    item = _create()

    body = client.patch(
        f"/items/{item['id']}",
        json={"title": "Концерт у сквері", "description": "Перенесли"},
    ).json()

    assert body["title"] == "Концерт у сквері"
    assert body["description"] == "Перенесли"
    assert body["status"] == "new"


def test_patch_missing_item_returns_404():
    storage.clear()

    assert client.patch("/items/999", json={"title": "Х"}).status_code == 404


def test_patch_unknown_status_returns_422():
    storage.clear()
    item = _create()

    response = client.patch(f"/items/{item['id']}", json={"status": "cancelled"})

    assert response.status_code == 422
    assert client.get(f"/items/{item['id']}").json()["status"] == "new"
