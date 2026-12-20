"""Пошук за словом у назві: GET /items?q= (issue #4)."""

import pytest
from fastapi.testclient import TestClient

from app.main import app
from app.storage import storage

client = TestClient(app)


@pytest.fixture(autouse=True)
def afisha():
    storage.clear()
    client.post("/items", json={"title": "Концерт у парку", "status": "in_progress"})
    client.post("/items", json={"title": "Нічний КОНЦЕРТ", "status": "new"})
    client.post("/items", json={"title": "Лекція про джаз", "description": "концерт після"})


def titles(query: str) -> list[str]:
    response = client.get(f"/items?{query}")
    assert response.status_code == 200
    return [item["title"] for item in response.json()]


@pytest.mark.parametrize("q", ["концерт", "КОНЦЕРТ", "Концерт", "кОнЦеРт"])
def test_search_ignores_case(q):
    assert titles(f"q={q}") == ["Концерт у парку", "Нічний КОНЦЕРТ"]


def test_search_matches_part_of_word():
    assert titles("q=джа") == ["Лекція про джаз"]


def test_search_does_not_look_into_description():
    assert "Лекція про джаз" not in titles("q=концерт")


def test_search_combines_with_status_filter():
    assert titles("q=концерт&status=in_progress") == ["Концерт у парку"]


def test_search_without_matches_returns_empty_list():
    assert titles("q=виставка") == []


@pytest.mark.parametrize("query", ["q=", "q=%20%20"])
def test_empty_search_returns_everything(query):
    assert len(titles(query)) == 3


def test_search_keeps_sorting():
    assert titles("q=концерт&sort=-created_at") == ["Нічний КОНЦЕРТ", "Концерт у парку"]
