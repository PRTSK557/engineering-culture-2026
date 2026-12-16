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
`INTERNAL_API_KEY`; 404 означає образ 0.1.1 або старший, де `/summary` ще немає):

```bash
curl -s -o /dev/null -w "%{http_code}\n" -H "X-Internal-Key: $INTERNAL_API_KEY" http://127.0.0.1:8000/summary
```

## Де логи

Контейнер пише в stdout, буферизацію вимкнено (`PYTHONUNBUFFERED=1`):

```bash
docker logs --tail 50 -f afisha
```

Локально `make run` пише в той самий термінал. Рядок
`RuntimeError: Змінна оточення APP_ENV не задана` означає, що контейнер
запущено без `-e APP_ENV=...`.

## Як відкотити реліз

Повний розбір з логами і часом: [docs/rollback.md](rollback.md). Відкат
починається з запуску попереднього тега:

```bash
docker rm -f afisha
docker run -d --name afisha -p 8000:8000 ghcr.io/prtsk557/engineering-culture-2026:v0.1.0
```
