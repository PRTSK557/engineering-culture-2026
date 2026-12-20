"""Лічильники запитів у пам'яті процесу.

Після перезапуску все починається з нуля: для навчального сервісу без
зовнішньої системи метрик цього досить. p95 рахується по останніх
`WINDOW` запитах, щоб пам'ять не росла разом із часом роботи.
"""

import math
import threading
from collections import Counter, deque

WINDOW = 10_000


class Metrics:
    def __init__(self) -> None:
        self._lock = threading.Lock()
        self.reset()

    def reset(self) -> None:
        self.requests_total = 0
        self.errors_total = 0
        self.status_codes: Counter[int] = Counter()
        self.durations: deque[float] = deque(maxlen=WINDOW)

    def observe(self, status: int, duration_ms: float) -> None:
        """Врахувати один запит. Викликається на кожен запит, незалежно від коду."""
        with self._lock:
            self.requests_total += 1
            if status >= 500:
                self.errors_total += 1
            self.status_codes[status] += 1
            self.durations.append(duration_ms)

    def snapshot(self) -> dict:
        with self._lock:
            return {
                "requests_total": self.requests_total,
                "errors_total": self.errors_total,
                "status_codes": {str(code): n for code, n in sorted(self.status_codes.items())},
                "duration_ms_p95": percentile(list(self.durations), 95),
            }


def percentile(values: list[float], q: float) -> float:
    """Найменше значення, нижче або рівно з яким лягли q відсотків (nearest rank)."""
    if not values:
        return 0.0
    ordered = sorted(values)
    rank = max(1, math.ceil(q / 100 * len(ordered)))
    return round(ordered[rank - 1], 2)


metrics = Metrics()
