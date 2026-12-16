# Onboarding

## Звіт, який написав я

Проєкт: https://github.com/LyahovchukSergiy/sensor-log (запасний проєкт курсу:
таблиця ротації для ЛР8 не опублікована, тому об'єктом став він).
Звіт: https://github.com/LyahovchukSergiy/sensor-log/issues/8
Час проходу: 2 хвилини (1 хв 31 с від клону до першого успішного запису).

Головне, де застряг: `npm ci` без `package-lock.json`, `docker build` до
створення `config.json`, незадокументована обов'язкова `SENSOR_LOG_TOKEN` і
порт 8080 у README проти 4000 у сервісі.

## Зауваження про мій README

Звіт: https://github.com/PRTSK557/engineering-culture-2026/issues/21

Закрито pull request https://github.com/PRTSK557/engineering-culture-2026/pull/32,
злитим після появи звіту:

1. Під час запуску видно `Starter Service` замість «Афіша подій». Додав у
   «Запуск» крок `cp .env.example .env` з рядком `APP_NAME=Афіша подій`.
2. Немає повної очікуваної відповіді `/health`. Дописав
   `{"status":"ok","version":"0.1.1"}`.
3. Немає прикладу `GET /items` для порожнього сховища. Додав команду і
   пояснення, що `[]` на свіжому сервісі це нормально.

Попутно знайшов сам: з 0.1.1 `APP_ENV` обов'язкова, і `make run` на чистому
клоні без `.env` не стартував би. Тепер `.env` з `APP_ENV=local` створюється
до `make run`, а змінна стоїть першою в таблиці конфігурації.
