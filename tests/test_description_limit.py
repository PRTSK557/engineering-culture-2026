"""A06:2025 Insecure Design: опис події обмежений, як і назва.

Без межі один POST з мегабайтним описом лягає в пам'ять процесу назавжди,
а серія таких запитів кладе сервіс для всіх.
"""

from fastapi.testclient import TestClient

from app.main import app
from app.models import DESCRIPTION_MAX_LENGTH
from app.storage import storage

client = TestClient(app)


def setup_function():
    storage.clear()


def test_description_at_limit_is_accepted():
    payload = {"title": "Лекція", "description": "а" * DESCRIPTION_MAX_LENGTH}

    response = client.post("/items", json=payload)

    assert response.status_code == 201


def test_too_long_description_is_rejected_on_create():
    payload = {"title": "Лекція", "description": "а" * (DESCRIPTION_MAX_LENGTH + 1)}

    response = client.post("/items", json=payload)

    assert response.status_code == 422
    assert storage.list_all() == []


def test_megabyte_description_is_rejected_on_create():
    payload = {"title": "Лекція", "description": "x" * 1_000_000}

    assert client.post("/items", json=payload).status_code == 422


def test_too_long_description_is_rejected_on_update():
    item_id = client.post("/items", json={"title": "Лекція"}).json()["id"]

    response = client.patch(
        f"/items/{item_id}", json={"description": "а" * (DESCRIPTION_MAX_LENGTH + 1)}
    )

    assert response.status_code == 422
    assert client.get(f"/items/{item_id}").json()["description"] == ""
