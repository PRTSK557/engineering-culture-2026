# Runbook

Афіша подій. Образ `ghcr.io/prtsk557/engineering-culture-2026`, порт 8000.

## Як запустити

З релізу (поточна версія і обов'язкова змінна):

```bash
docker run -d --name afisha -p 8000:8000 \
  -e APP_ENV=production -e INTERNAL_API_KEY="$INTERNAL_API_KEY" \
  ghcr.io/prtsk557/engineering-culture-2026:v0.1.1
```

З коду (`.env` з `APP_ENV=local` уже лежить у корені):

```bash
make run
```

Перезапуск контейнера:

```bash
docker restart afisha
```

## Як перевірити, що сервіс живий

```bash
curl -s http://127.0.0.1:8000/health
```

Очікувано: `{"status":"ok","version":"0.1.1"}`. Порожня відповідь або
`Connection refused` означає, що процес не піднявся: дивіться логи нижче.

Службове зведення, у коду з `main` (очікувано 200; 503 означає, що не задано
`INTERNAL_API_KEY`; 404 означає образ 0.1.1 або старіший, де `/summary` ще немає):

```bash
curl -s -o /dev/null -w "%{http_code}\n" -H "X-Internal-Key: $INTERNAL_API_KEY" http://127.0.0.1:8000/summary
```

Перевірка з кодом виходу (0 живий, 1 відповів не 200, 2 не відповів за 3 с):

```bash
python3 tools/healthcheck.py http://127.0.0.1:8000; echo $?
```

Стан сервісу з моменту старту: запити, 5xx, коди відповіді, p95 у мс
(цілі в [docs/slo.md](slo.md)):

```bash
curl -s http://127.0.0.1:8000/metrics
```

## Де логи

Логи це stdout сервісу, один рядок JSON на подію: `ts` (UTC), `level`,
`event`, а в рядках `"event": "request"` ще `request_id`, `method`, `path`,
`status`, `duration_ms`. Той самий `request_id` клієнт отримує заголовком
`X-Request-ID`. Локально вони там, куди перенаправлено `make run`:

```bash
make run > service.log 2>&1
grep '"level": "error"' service.log | tail -20        # 5xx і падіння, з полем error
grep '"request_id": "<id зі скарги>"' service.log     # один конкретний запит
```

Контейнер пише в stdout, буферизацію вимкнено (`PYTHONUNBUFFERED=1`):

```bash
docker logs --tail 50 -f afisha
```

Рядок
`RuntimeError: Змінна оточення APP_ENV не задана` означає, що контейнер
запущено без `-e APP_ENV=...`.

## Сервіс віддає 500

Ознака: клієнти скаржаться на помилки, `/health` при цьому може бути 200.
Розбір реального випадку:
[docs/postmortems/2026-12-20-items-500-zero-division.md](postmortems/2026-12-20-items-500-zero-division.md).

1. Чи є 5xx і скільки (`errors_total` проти `requests_total`):

```bash
curl -s http://127.0.0.1:8000/metrics
```

2. Коли почалось, який шлях і який виняток (поле `error`):

```bash
grep '"status": 500' service.log | head -1
grep -c '"status": 500' service.log
grep '"level": "error"' service.log | grep -o '"path": "[^"]*", "status": 500.*' | sort | uniq -c
```

3. Де саме: трасування в тому самому файлі, одразу після рядка з 500:

```bash
grep -m1 -A40 '"status": 500' service.log | grep -E 'File "|Error'
```

4. Перше, що робимо: прибираємо зміну, яка це принесла (revert або гілка, що
   відключає модуль, через pull request), і лише потім виправляємо. Перевірка
   відновлення: healthcheck і навантаження довше за півтори хвилини без 500:

```bash
python3 tools/healthcheck.py http://127.0.0.1:8000; echo $?
python3 tools/load.py --seconds 120
```

## Як відкотити реліз

Повний розбір з логами і часом: [docs/rollback.md](rollback.md). Відкат
починається з запуску попереднього тега:

```bash
docker rm -f afisha
docker run -d --name afisha -p 8000:8000 ghcr.io/prtsk557/engineering-culture-2026:v0.1.0
```
