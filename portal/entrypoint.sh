#!/bin/sh

if [ "$DATABASE" = "postgres" ]
then
    echo "Waiting for postgres..."

    # while ! nc -z $SQL_HOST $SQL_PORT; do
    while ! nc -z $POSTGRES_HOST $POSTGRES_PORT; do
      sleep 0.1
    done

    echo "PostgreSQL started"
fi

# exec "$@"

flask db init  # Only run on initial
flask db migrate  # Only use after updating models
flask db upgrade
# flask run --host=0.0.0.0 
# flask run --host=0.0.0.0  -- 4000
# flask run --host=0.0.0.0 
flask run --host=$FLASK_RUN_ADDR 
# gunicorn -w 4 --bind 0.0.0.0:80 flask:app
# gunicorn -w 4 --bind 0.0.0.0:80 flask:app
# gunicorn -w 4 --bind 0.0.0.0:4000 flask:app
