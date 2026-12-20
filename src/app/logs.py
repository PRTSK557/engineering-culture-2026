"""Структуровані логи: одна подія це один рядок JSON у stdout.

Обов'язкові поля кожного рядка: `ts` (UTC з поясом, ISO 8601), `level` і
`event`. Решта приходить як іменовані аргументи `log_event`, наприклад
`request_id`, `method`, `path`, `status`, `duration_ms` у рядку про запит.
Пишемо в stdout, бо саме його збирають `make run > service.log` і `docker logs`.
"""

import json
import logging
import sys
from datetime import UTC, datetime

LOGGER_NAME = "app"


class JsonFormatter(logging.Formatter):
    """Перетворює запис logging на рядок JSON."""

    def format(self, record: logging.LogRecord) -> str:
        line = {
            "ts": datetime.fromtimestamp(record.created, UTC).isoformat(),
            "level": record.levelname.lower(),
            "event": record.getMessage(),
        }
        line.update(getattr(record, "fields", {}))
        return json.dumps(line, ensure_ascii=False, default=str)


class StdoutHandler(logging.StreamHandler):
    """Пише в поточний sys.stdout, а не в той, що був на момент імпорту."""

    @property
    def stream(self):
        return sys.stdout

    @stream.setter
    def stream(self, _value):
        pass


def _build_logger() -> logging.Logger:
    logger = logging.getLogger(LOGGER_NAME)
    if not logger.handlers:
        handler = StdoutHandler()
        handler.setFormatter(JsonFormatter())
        logger.addHandler(handler)
    logger.setLevel(logging.INFO)
    logger.propagate = False
    return logger


logger = _build_logger()


def log_event(event: str, level: int = logging.INFO, **fields) -> None:
    """Записати подію `event` з довільними полями."""
    logger.log(level, event, extra={"fields": fields})


def level_for_status(status: int) -> int:
    """info до 400, warning від 400 до 500, error від 500."""
    if status >= 500:
        return logging.ERROR
    if status >= 400:
        return logging.WARNING
    return logging.INFO
