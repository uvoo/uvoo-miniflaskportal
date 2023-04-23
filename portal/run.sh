#!/bin/bash
set -ea

FLASK_APP=portal
# FLASK_ENV=development
FLASK_DEBUG=True
SQLALCHEMY_TRACK_MODIFICATIONS=True
# FLASK_RUN_PORT=4000
# flask run
# envtpl --keep-template config.yaml.tpl
flask run -h 0.0.0.0 --port=4000
