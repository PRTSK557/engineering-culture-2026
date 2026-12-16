# Відкат 0.1.1 на 0.1.0

Репетиція 16.12.2026, Docker Desktop 4.103 на Windows, образи з GHCR.

## Що сталось

Запуск 0.1.1 тією самою командою, що й 0.1.0, змінений лише тег:

```bash
date +%H:%M:%S        # 22:00:02
docker run --rm -p 8000:8000 ghcr.io/prtsk557/engineering-culture-2026:v0.1.1
```

Контейнер завершився через 5 секунд з кодом 3. Лог дослівно:

```
Стартує Starter Service, оточення 
INFO:     Started server process [1]
INFO:     Waiting for application startup.
ERROR:    Traceback (most recent call last):
  File "/usr/local/lib/python3.12/site-packages/starlette/routing.py", line 661, in lifespan
    async with self.lifespan_context(app) as maybe_state:
               ^^^^^^^^^^^^^^^^^^^^^^^^^^
  File "/usr/local/lib/python3.12/contextlib.py", line 210, in __aenter__
    return await anext(self.gen)
           ^^^^^^^^^^^^^^^^^^^^^
  File "/usr/local/lib/python3.12/site-packages/fastapi/routing.py", line 265, in merged_lifespan
    async with nested_context(app) as maybe_nested_state:
               ^^^^^^^^^^^^^^^^^^^
  File "/usr/local/lib/python3.12/contextlib.py", line 210, in __aenter__
    return await anext(self.gen)
           ^^^^^^^^^^^^^^^^^^^^^
  File "/app/src/app/config.py", line 42, in lifespan
    raise RuntimeError(
RuntimeError: Змінна оточення APP_ENV не задана. Сервіс не стартує без неї: задайте APP_ENV в оточенні контейнера, наприклад APP_ENV=local.

ERROR:    Application startup failed. Exiting.
```

Процес стартував, застосунок почав підніматись і впав на lifespan. Тести
пайплайна цього не бачили: вони не піднімають сервер, і CI на цій зміні був
зелений.

## Як зрозуміли

```
RuntimeError: Змінна оточення APP_ENV не задана. Сервіс не стартує без неї: задайте APP_ENV в оточенні контейнера, наприклад APP_ENV=local.
```

Цей рядок одразу каже і причину, і що робити. Від падіння до розуміння кілька
секунд: досить прочитати останній `ERROR` над `Application startup failed`.
Порожнє місце після «оточення» в першому рядку логу підтверджує те саме.

## Що зробили

Правило: спершу повернути робочу версію, потім розбиратись. Відкат це той
самий запуск з попереднім тегом:

```bash
docker run --rm -p 8000:8000 ghcr.io/prtsk557/engineering-culture-2026:v0.1.0
curl http://127.0.0.1:8000/health
date +%H:%M:%S        # 22:00:14
```

Відповідь `/health`:

```json
{"status":"ok","version":"0.1.0"}
```

Час від першого запуску 0.1.1 (22:00:02) до зеленого `/health` на 0.1.0
(22:00:14): 12 секунд, тобто 0,2 хвилини. Образ 0.1.0 уже лежав локально;
з порожнім кешем до цього часу додається `docker pull`.

## Що далі

0.1.1 запускається правильно, коли оточення задане. Це той самий образ, який
щойно падав, змінилась лише конфігурація:

```bash
docker run --rm -p 8000:8000 -e APP_ENV=production ghcr.io/prtsk557/engineering-culture-2026:v0.1.1
curl http://127.0.0.1:8000/health
```

```json
{"status":"ok","version":"0.1.1"}
```

README тепер каже саме цю команду: `v0.1.1` з `-e APP_ENV=production`. Вона
перевірена тут, а команда без `-e` для 0.1.1 не працює.

## Що зробили б інакше

У release notes 0.1.1 перше речення мало бути «потрібна дія: задайте
`APP_ENV`», а команда запуску в README мала змінитись у тому самому pull
request, що і код, а не після релізу. І в пайплайні варто піднімати сам образ
і стукати в `/health`, а не лише збирати його: тоді зміна, яка кладе сервіс
на старті, не пройшла б зеленою.
