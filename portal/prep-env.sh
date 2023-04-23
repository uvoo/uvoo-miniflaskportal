#!/bin/bash
set -eux
# run this via "source prep-env.sh"

# sudo apt-get install -y pkg-config libsystemd-dev libsystemd-dev libpq-dev python3-dev postgresql curl jq python3-pipi python3.10-venv
sudo apt-get install -y pkg-config libsystemd-dev libsystemd-dev libpq-dev python3-dev postgresql curl jq python3-pip python3.11-venv python3.11 python3.11-dev python3.11-pip
# sudo apt-get install -y pkg-config libsystemd-dev libsystemd-dev libpq-dev python3.10-venv postgresql curl jq
deactivate || true
# rm -rf *.egg-info __pycache__/ venv || true
python3.11 -m venv venv
echo done
. venv/bin/activate
# pip3 install -U pip wheel
pip3 install -U -r requirements.txt
# pip3 install -e .  # remove -e (editable) if not dev environment or unwanted.

# Create database user & database.
# busk
# ./create-db.sh
# ./create-db.sh drop  # Adding drop will drop user & database first
# flask db init  # Only run on initial
# flask db migrate  # Only use after updating models
flask db upgrade
# psql -U ${POSTGRES_USER} -d ${POSTGRES_DB} -a -f sql/seed-data.sql
psql -a -f sql/seed-data.sql
echo "To run type: ./run.sh"
echo "============================="
echo "Access in web browser: via http://localhost:4000/"
