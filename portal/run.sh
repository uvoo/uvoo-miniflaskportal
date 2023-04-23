#!/bin/sh
set -eu
if [ ! -d "migrations" ]; then
  flask db init
fi
flask db migrate
flask db upgrade
flask run -h 0.0.0.0 --port=${APP_PORT}
