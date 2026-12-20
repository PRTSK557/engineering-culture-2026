"""Вікно звернень після першого оновлення (інцидент 2026-12-20).

Постмортем: docs/postmortems/2026-12-20-items-500-zero-division.md. До
виправлення через WINDOW_SECONDS після старту кожен третій виклик ділив на
порожній список, і GET /items відповідав 500.
"""

from fastapi.testclient import TestClient

from app import archive
from app.archive import SAMPLE_EVERY, WINDOW_SECONDS, RecentWindow
from app.main import app
from app.storage import storage


class FakeClock:
    def __init__(self) -> None:
        self.now = 1000.0

    def __call__(self) -> float:
        return self.now


def make_window(monkeypatch) -> tuple[RecentWindow, FakeClock]:
    clock = FakeClock()
    monkeypatch.setattr(archive.time, "monotonic", clock)
    return RecentWindow(), clock


def test_average_every_third_call_in_first_window(monkeypatch):
    window, _ = make_window(monkeypatch)

    results = [window.observe(n) for n in (2, 4, 6)]

    assert results[:2] == [None, None]
    assert results[2] == 4.0


def test_no_crash_after_window_rotated(monkeypatch):
    window, clock = make_window(monkeypatch)
    for n in range(SAMPLE_EVERY * 2):
        window.observe(n)

    clock.now += WINDOW_SECONDS + 1
    results = [window.observe(5) for _ in range(SAMPLE_EVERY * 10)]

    averages = [value for value in results if value is not None]
    assert averages and all(value == 5.0 for value in averages)


def test_new_window_forgets_old_values_once(monkeypatch):
    window, clock = make_window(monkeypatch)
    window.observe(100)
    window.observe(100)

    clock.now += WINDOW_SECONDS
    assert window.observe(1) == 1.0
    assert [window.observe(3) for _ in range(SAMPLE_EVERY)][-1] == 2.5


def test_empty_window_returns_none_instead_of_dividing(monkeypatch):
    window, _ = make_window(monkeypatch)
    window._seen.clear()

    assert window._average() is None


def test_list_endpoint_survives_rotated_window(monkeypatch):
    """Той самий зонд, що й валідатор: вікно давно оновилось, дев'ять GET /items."""
    monkeypatch.setattr(archive.window, "_started", archive.window._started - 10**6)
    storage.clear()
    client = TestClient(app, raise_server_exceptions=False)

    codes = [client.get("/items").status_code for _ in range(9)]

    assert codes == [200] * 9
