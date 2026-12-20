#!/usr/bin/env python3
"""Перевірка доступності: чи відповідає сервіс 200 на /health.

    python3 tools/healthcheck.py http://127.0.0.1:8000
    echo $?    # 0 живий, 1 відповів не 200, 2 не відповів зовсім

Шлях /health скрипт дописує сам. Таймаут обов'язковий: перевірка, яка висить
вічно, гірша за її відсутність. Тільки стандартна бібліотека.
"""

from __future__ import annotations

import argparse
import sys
import urllib.error
import urllib.request

OK, UNHEALTHY, UNREACHABLE = 0, 1, 2


def check(base_url: str, timeout: float) -> tuple[int, str]:
    url = base_url.rstrip("/") + "/health"
    try:
        with urllib.request.urlopen(url, timeout=timeout) as response:
            status = response.status
    except urllib.error.HTTPError as error:
        return UNHEALTHY, f"{url} відповів {error.code}"
    except (urllib.error.URLError, TimeoutError, OSError) as error:
        reason = getattr(error, "reason", error)
        return UNREACHABLE, f"{url} не відповів: {reason}"
    if status == 200:
        return OK, f"{url} 200"
    return UNHEALTHY, f"{url} відповів {status}"


def main() -> int:
    parser = argparse.ArgumentParser(description="Перевірка /health сервісу")
    parser.add_argument("url", nargs="?", default="http://127.0.0.1:8000", help="адреса сервісу")
    parser.add_argument("--timeout", type=float, default=3.0, help="таймаут у секундах")
    args = parser.parse_args()
    code, message = check(args.url, args.timeout)
    print(("OK   " if code == OK else "FAIL ") + message, file=sys.stderr)
    return code


if __name__ == "__main__":
    sys.exit(main())
