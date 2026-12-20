[![CI](https://github.com/PRTSK557/engineering-culture-2026/actions/workflows/ci.yml/badge.svg)](https://github.com/PRTSK557/engineering-culture-2026/actions/workflows/ci.yml)

# Афіша подій

## Призначення

Афіша подій це невеликий вебсервіс, де організатори студентських заходів
збирають події в одному місці, а всі охочі бачать, що відбувається і що вже
минуло. Кожна подія має назву, опис, дату створення і статус: `new` означає
чернетку, `in_progress` анонсовану подію, `done` подію, яка вже відбулась.
Дані живуть у пам'яті процесу і зникають після перезапуску.

| Метод і шлях | Що робить |
| --- | --- |
| `GET /health` | перевірка, що сервіс живий, і його версія |
| `GET /items` | список подій; `?status=in_progress` лишає один статус, `?sort=-created_at` показує новіші першими, `?q=слово` шукає в назві без урахування регістру |
| `POST /items` | додати подію: назва до 200 символів, опис до 2000 |
| `GET /items/{id}` | одна подія за номером |
| `PATCH /items/{id}` | змінити назву, опис або статус; не передані поля лишаються як були |
| `DELETE /items/{id}` | прибрати подію з афіші: 204, а для неіснуючої 404 |
| `GET /summary` | службове текстове зведення для розсилки, лише із заголовком `X-Internal-Key` |
| `GET /metrics` | лічильники з моменту старту: `requests_total`, `errors_total` (5xx), коди відповіді, `duration_ms_p95` |

Кожен запит пише в stdout один рядок JSON і повертає заголовок `X-Request-ID`.

## Вимоги

- Python 3.12 або новіший
- `make` (на Linux і macOS є; на Windows беріть Codespaces або WSL)
- Docker, лише для `make build` і запуску з релізу

Або GitHub Codespaces: на сторінці репозиторію кнопка «Code», вкладка
«Codespaces», «Create codespace on main». Тоді встановлювати нічого не треба.

## Запуск

```bash
git clone https://github.com/PRTSK557/engineering-culture-2026.git
cd engineering-culture-2026
cp .env.example .env
```

Відкрийте `.env` і впишіть два рядки. Без `APP_ENV` сервіс не стартує,
`APP_NAME` показує назву продукту замість типової `Starter Service`:

```bash
APP_ENV=local
APP_NAME=Афіша подій
```

Тепер запуск:

```bash
make run
```

Перший запуск створює віртуальне оточення і ставить залежності, це займає
хвилину. `make run` тримає термінал зайнятим, тому перевіряйте сервіс з
другого вікна:

```bash
curl http://127.0.0.1:8000/health
```

Очікувана відповідь:

```json
{"status":"ok","version":"0.1.1"}
```

Список подій на свіжому сервісі порожній, і `[]` це нормальна відповідь:

```bash
curl http://127.0.0.1:8000/items
```

```json
[]
```

Документація API відкривається в браузері на `http://127.0.0.1:8000/docs`.

### З релізу, без Python

Лише Docker:

```bash
docker run --rm -p 8000:8000 -e APP_ENV=production ghcr.io/prtsk557/engineering-culture-2026:v0.1.1
```

Перевірка та сама: `curl http://127.0.0.1:8000/health` має віддати
`"version":"0.1.1"`. Без `-e APP_ENV=...` версія 0.1.1 не стартує, розбір у
[docs/rollback.md](docs/rollback.md). Список змін між версіями в [CHANGELOG.md](CHANGELOG.md).

## Конфігурація

Усі налаштування сервіс читає зі змінних оточення в `src/app/config.py`.
Локально їх зручно тримати у `.env`, скопійованому з `.env.example`. Файл
`.env` живе тільки на вашій машині і в git не потрапляє, за цим стежить
`.gitignore`. Порожнє значення означає «взяти типове з `config.py`».

| Змінна | Що робить | Типове значення |
| --- | --- | --- |
| `APP_ENV` | назва оточення: `local`, `staging`, `production`; **обов'язкова**, без неї сервіс не стартує | немає |
| `APP_NAME` | назва сервісу у виводі під час старту і в `/docs` | `Starter Service` |
| `APP_HOST` | адреса, на якій слухає сервіс | `127.0.0.1` |
| `APP_PORT` | порт; змініть, якщо 8000 зайнятий | `8000` |
| `APP_LOG_LEVEL` | рівень докладності журналу | `info` |
| `APP_RELOAD` | `1` перезапускає сервіс при зміні коду | `0` |
| `INTERNAL_API_KEY` | ключ до службового `GET /summary` у заголовку `X-Internal-Key`; без нього `/summary` віддає 503 | немає |

У контейнер змінні передаються прапорцем `-e`, наприклад
`-e APP_ENV=production -e INTERNAL_API_KEY=...`.

## Тести

```bash
make test
make lint
```

`make test` проганяє тести і закінчується рядком на кшталт `77 passed`.
`make lint` перевіряє форматування (`ruff format --check`) і правила лінтера
(`ruff check`) і закінчується `All checks passed!`. Обидві команди мають бути
зеленими перед кожним pull request.

Ті самі перевірки можна запускати перед кожним комітом автоматично:

```bash
.venv/bin/pre-commit install
```

Відформатувати код: `.venv/bin/python -m ruff format .`

## Документація

- Сайт документації: https://prtsk557.github.io/engineering-culture-2026/
- Тека [docs/](docs/): [runbook](docs/runbook.md), [SLO](docs/slo.md), [безпека](docs/security.md),
  [рішення (ADR)](docs/adr/), [відкат релізу](docs/rollback.md)
- [CHANGELOG.md](CHANGELOG.md), [SECURITY.md](SECURITY.md)
- Правила роботи з гілками, комітами і pull request:
  [CONTRIBUTING.md](CONTRIBUTING.md)

Що тут свідомо недороблено: розмежування доступу до змін подій немає, а
лічильники `/metrics` живуть у пам'яті і обнуляються після перезапуску.
