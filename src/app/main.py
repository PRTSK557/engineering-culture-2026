"""HTTP-шар сервісу: ендпойнти, рядок логу і лічильники на кожен запит."""

import logging
import time
import uuid

from fastapi import FastAPI, HTTPException, Request, Response

from app import __version__
from app.config import settings
from app.logs import level_for_status, log_event
from app.metrics import metrics
from app.models import Item, ItemCreate, ItemStatus, ItemUpdate
from app.reports import router as reports_router
from app.storage import storage
from app.summary import router as summary_router

app = FastAPI(title=settings.app_name, version=__version__, lifespan=settings.lifespan)

log_event("service.start", app=settings.app_name, env=settings.app_env, version=__version__)
app.include_router(summary_router)
app.include_router(reports_router)


@app.middleware("http")
async def log_requests(request: Request, call_next):
    """Один запит це один рядок JSON і один крок лічильників.

    Падіння всередині ендпойнта теж потрапляє і в лог (status 500, клас
    винятку), і в errors_total, а виняток летить далі до uvicorn: без цього
    try аварія проходила б повз лог, і доступність лишалась би 100%.
    """
    request_id = uuid.uuid4().hex[:16]
    started = time.perf_counter()
    try:
        response = await call_next(request)
    except Exception as error:
        duration_ms = round((time.perf_counter() - started) * 1000, 2)
        metrics.observe(500, duration_ms)
        log_event(
            "request",
            logging.ERROR,
            request_id=request_id,
            method=request.method,
            path=request.url.path,
            status=500,
            duration_ms=duration_ms,
            error=type(error).__name__,
        )
        raise
    duration_ms = round((time.perf_counter() - started) * 1000, 2)
    metrics.observe(response.status_code, duration_ms)
    log_event(
        "request",
        level_for_status(response.status_code),
        request_id=request_id,
        method=request.method,
        path=request.url.path,
        status=response.status_code,
        duration_ms=duration_ms,
    )
    response.headers["X-Request-ID"] = request_id
    return response


@app.get("/metrics")
def get_metrics() -> dict:
    """Лічильники з моменту старту процесу: запити, 5xx, коди відповіді, p95."""
    return metrics.snapshot()


@app.get("/health")
def health() -> dict[str, str]:
    """Проста перевірка живості. Потрібна пайплайну і моніторингу."""
    return {"status": "ok", "version": __version__}


@app.get("/items", response_model=list[Item])
def list_items(
    status: ItemStatus | None = None, sort: str = "created_at", q: str | None = None
) -> list[Item]:
    newest_first = sort.startswith("-")
    field = sort.lstrip("-")
    if field != "created_at":
        raise HTTPException(status_code=422, detail="Сортувати можна лише за created_at")
    items = storage.list_all()
    if status is not None:
        items = [item for item in items if item.status == status]
    needle = (q or "").strip().casefold()
    if needle:
        # Підрядок у назві без урахування регістру; опис свідомо не шукаємо (#4).
        items = [item for item in items if needle in item.title.casefold()]
    return sorted(items, key=lambda item: item.created_at, reverse=newest_first)


@app.post("/items", response_model=Item, status_code=201)
def create_item(payload: ItemCreate) -> Item:
    item = storage.add(payload)
    log_event("item.created", item_id=item.id, status_value=item.status.value)
    return item


@app.get("/items/{item_id}", response_model=Item)
def get_item(item_id: int) -> Item:
    item = storage.get(item_id)
    if item is None:
        raise HTTPException(status_code=404, detail="Запис не знайдено")
    return item


@app.patch("/items/{item_id}", response_model=Item)
def update_item(item_id: int, payload: ItemUpdate) -> Item:
    item = storage.update(item_id, payload)
    if item is None:
        raise HTTPException(status_code=404, detail="Запис не знайдено")
    return item


@app.delete("/items/{item_id}", status_code=204)
def delete_item(item_id: int) -> Response:
    if not storage.delete(item_id):
        raise HTTPException(status_code=404, detail="Запис не знайдено")
    return Response(status_code=204)
