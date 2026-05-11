#!/bin/sh
set -eu

: "${APP_FLASK_PORT:=8080}"
: "${DB_PORT:=5432}"

if [ -n "${DB_HOST:-}" ]; then
  echo "Waiting for postgres at ${DB_HOST}:${DB_PORT}..."
  until nc -z "$DB_HOST" "$DB_PORT"; do
    sleep 2
  done
fi

envtpl --keep-template config.yaml.tpl

case "$(printf '%s' "${DB_UPDATE:-true}" | tr '[:upper:]' '[:lower:]')" in
  1|true|yes)
    flask db upgrade
    ;;
esac

case "$(printf '%s' "${SEED_DATA:-false}" | tr '[:upper:]' '[:lower:]')" in
  1|true|yes)
    psql "$SQLALCHEMY_DATABASE_URI" -a -f sql/seed-data.sql
    ;;
esac

case "$(printf '%s' "${APP_GUNICORN:-${APP_GUNNICORN:-true}}" | tr '[:upper:]' '[:lower:]')" in
  1|true|yes)
    exec gunicorn \
      --workers "${GUNICORN_WORKERS:-2}" \
      --bind "0.0.0.0:${APP_FLASK_PORT}" \
      --access-logfile - \
      --error-logfile - \
      'portal:app'
    ;;
esac

exec flask run -h 0.0.0.0 --port="${APP_FLASK_PORT}"
