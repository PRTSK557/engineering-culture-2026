import json

import pytest
from fastapi.testclient import TestClient

from app.main import app
from app.metrics import metrics, percentile
from app.storage import storage


@app.get("/_test_boom")
def _boom():
    raise RuntimeError("навмисне падіння для тесту")


client = TestClient(app, raise_server_exceptions=False)


@pytest.fixture(autouse=True)
def fresh():
    storage.clear()
    metrics.reset()


def request_lines(text: str) -> list[dict]:
    rows = [json.loads(line) for line in text.splitlines() if line.startswith("{")]
    return [row for row in rows if row.get("event") == "request"]


def test_each_request_is_one_json_line_with_fields(capsys):
    client.get("/health")
    client.get("/items/987654")

    rows = request_lines(capsys.readouterr().out)

    assert len(rows) == 2
    for row in rows:
        assert {
            "ts",
            "level",
            "event",
            "request_id",
            "method",
            "path",
            "status",
            "duration_ms",
        } <= set(row)
        assert row["ts"].endswith("+00:00")
    assert rows[0]["request_id"] != rows[1]["request_id"]
    assert rows[0]["level"] == "info"
    assert rows[1]["level"] == "warning"
    assert rows[1]["path"] == "/items/987654"


def test_request_id_is_returned_and_logged(capsys):
    response = client.get("/health")

    row = request_lines(capsys.readouterr().out)[0]
    assert response.headers["X-Request-ID"] == row["request_id"]


def test_crash_inside_endpoint_is_logged_and_counted(capsys):
    response = client.get("/_test_boom")

    assert response.status_code == 500
    row = request_lines(capsys.readouterr().out)[0]
    assert row["status"] == 500
    assert row["level"] == "error"
    assert row["error"] == "RuntimeError"
    assert client.get("/metrics").json()["errors_total"] == 1


def test_metrics_count_every_request_and_split_by_code():
    client.get("/items")
    client.get("/items/987654")
    client.post("/items", json={"title": ""})

    body = client.get("/metrics").json()

    assert body["requests_total"] == 3
    assert body["errors_total"] == 0
    assert body["status_codes"] == {"200": 1, "404": 1, "422": 1}
    assert body["duration_ms_p95"] >= 0


def test_item_created_event_replaces_print(capsys):
    client.post("/items", json={"title": "Лекція"})

    rows = [
        json.loads(line) for line in capsys.readouterr().out.splitlines() if line.startswith("{")
    ]
    assert any(row["event"] == "item.created" and row["item_id"] == 1 for row in rows)


def test_percentile_nearest_rank():
    assert percentile([], 95) == 0.0
    assert percentile([10.0] * 90 + [2000.0] * 10, 95) == 2000.0
    assert percentile([1.0, 2.0, 3.0, 4.0], 50) == 2.0
