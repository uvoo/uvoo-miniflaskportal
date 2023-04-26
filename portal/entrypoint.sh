#!/bin/bash
set -eux

if [ "$DB_NAME" = "postgres" ]
then
  echo "Waiting for postgres..."

  while ! nc -z $DB_HOST $DB_PORT; do
    sleep 5 
  done

  echo "PostgreSQL started"
fi

envtpl --keep-template config.yaml.tpl

if [ "${DB_UPDATE:-True}" = "True" ]; then
echo yes
exit
  if [ ! -f "migrations/env.py" ]; then
	flask db init
	psql -a -f sql/seed-data.sql
	# psql -a -f sql/demo-data.sql
  fi

  flask db migrate
  flask db upgrade
fi

# flask run -h 0.0.0.0 --port=${APP_FLASK_PORT}
# flask run -h 0.0.0.0 --port=${APP_FLASK_PORT} ${APP_FLASK_CERT} 
# gunicorn -w 4 -b 0.0.0.0:${APP_FLASK_PORT} 'portal:portal'
if [ "${APP_GUNNICORN}" = "True" ]; then
  gunicorn -w 4 -b 0.0.0.0:${APP_FLASK_PORT} --keyfile /app/key.pem --certfile /app/cert.pem 'portal:app' 
else
  flask run -h 0.0.0.0 --port=${APP_FLASK_PORT} ${APP_FLASK_CERT} 
fi
