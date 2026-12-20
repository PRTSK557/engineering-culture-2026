import csv
import io

import pytest
from fastapi.testclient import TestClient

from app.main import app
from app.storage import storage

client = TestClient(app, raise_server_exceptions=False)


@pytest.fixture(autouse=True)
def export_dir(tmp_path, monkeypatch):
    """Експорт пише відносно поточної теки: кожен тест у власній.

    Робоча тека вкладена на два рівні, щоб навіть на непочиненому модулі
    ../ і ../../ лишались усередині tmp_path і не смітили на диску.
    """
    storage.clear()
    work = tmp_path / "a" / "b"
    work.mkdir(parents=True)
    monkeypatch.chdir(work)
    return work


def test_summary_counts_statuses():
    client.post("/items", json={"title": "Перший"})
    client.post("/items", json={"title": "Другий"})

    assert client.get("/reports/summary").json()["new"] == 2


def test_export_contains_created_items():
    client.post("/items", json={"title": "Концерт"})
    client.post("/items", json={"title": "Заявка, з комою"})

    response = client.get("/reports/export.csv")

    assert response.status_code == 200
    assert response.headers["content-type"].startswith("text/csv")
    rows = list(csv.reader(io.StringIO(response.text)))
    assert rows[0] == ["id", "title", "status", "created_at"]
    assert [row[1] for row in rows[1:]] == ["Концерт", "Заявка, з комою"]


def test_export_keeps_copy_in_export_dir(export_dir):
    client.post("/items", json={"title": "Концерт"})

    response = client.get("/reports/export.csv", params={"filename": "week.csv"})

    assert response.status_code == 200
    assert (export_dir / "exports" / "week.csv").read_bytes() == response.content


@pytest.mark.parametrize(
    "filename",
    ["../escaped.csv", "../../escaped.csv", "sub/escaped.csv", "..", "", "items.txt"],
)
def test_export_filename_cannot_leave_export_dir(export_dir, filename):
    response = client.get("/reports/export.csv", params={"filename": filename})

    assert response.status_code == 422
    written = [path for path in export_dir.parent.parent.rglob("*") if path.is_file()]
    assert written == []
