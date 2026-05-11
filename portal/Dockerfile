FROM python:3.11-slim

WORKDIR /app

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    FLASK_APP=portal

RUN apt-get update \
    && apt-get install -y --no-install-recommends curl netcat-openbsd postgresql-client \
    && rm -rf /var/lib/apt/lists/*

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY sql ./sql
COPY portal ./portal
COPY config.yaml.tpl . 
COPY migrations . ./migrations
COPY entrypoint.sh . 
COPY setup.py . 
COPY README.md .

RUN chmod 0755 ./entrypoint.sh \
    && adduser --disabled-password --gecos "" appuser \
    && chown -R appuser:appuser /app

USER appuser
EXPOSE 8080

ENTRYPOINT ["./entrypoint.sh"]
