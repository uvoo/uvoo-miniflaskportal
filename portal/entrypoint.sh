#!/bin/sh
set -eux

if [ "$DB_NAME" = "postgres" ]
then
  echo "Waiting for postgres..."

  while ! nc -z $DB_HOST $DB_PORT; do
    sleep 0.9
  done

  echo "PostgreSQL started"
fi

envtpl --keep-template config.yaml.tpl
if [ ! -d "migrations" ]; then
  flask db init
  psql -a -f sql/seed-data.sql
  # psql -a -f sql/demo-data.sql
fi

flask db migrate
flask db upgrade
# flask run -h 0.0.0.0 --port=${APP_FLASK_PORT}
flask run -h 0.0.0.0 --port=${APP_FLASK_PORT} ${APP_FLASK_CERT} 
