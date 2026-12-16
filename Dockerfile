FROM python:3.12-slim

WORKDIR /app

# Конфігурація приходить зі змінних оточення, а не з .env у образі: .env сюди
# не копіюється взагалі. Задаємо лише те, без чого образ не працює.
# PYTHONPATH: код лежить у src/app, а пакет в образ не встановлюється.
# APP_HOST=0.0.0.0: 127.0.0.1 усередині контейнера недосяжна ззовні.
# Перші дві змінні вимикають байткод і буферизацію, щоб логи йшли одразу.
ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    PYTHONPATH=/app/src \
    APP_HOST=0.0.0.0

# Залежності окремим шаром до коду: поки requirements.txt не змінився, цей шар
# береться з кешу, і зміна коду перезбирає лише останній COPY.
COPY requirements.txt ./
RUN pip install --no-cache-dir -r requirements.txt

COPY src/ ./src/

# Процес працює не від root: окремий користувач з uid 1000.
RUN useradd --create-home --uid 1000 app && chown -R app:app /app
USER app

# Той самий запуск, що й `make run`: хост і порт беруться з оточення.
EXPOSE 8000
CMD ["python", "-m", "app"]
