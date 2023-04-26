# FROM python:slim-bullseye
FROM python:bullseye
# FROM ubuntu:22.04
# FROM python:3.11.3-bullseye
# FROM python:3.11.3-bullseye
WORKDIR /app
ENV WDIR $WORKDIR 
RUN apt-get update 
RUN apt-get install -y postgresql-client curl
# RUN apt-get install -y pkg-config libsystemd-dev libsystemd-dev libpq-dev python3-dev postgresql curl jq python3-pip python3.11-venv python3.11 python3.11-dev python3.11-pip
# RUN apt-get install -y pkg-config libsystemd-dev libsystemd-dev libpq-dev python3-dev postgresql curl jq python3-pip python3.11-venv python3.11 python3.11-dev python3.11-pip
COPY sql ./sql
COPY portal ./portal
COPY requirements.txt . 
COPY config.yaml.tpl . 
COPY migrations . ./migrations
COPY entrypoint.sh . 
COPY *.pem . 
COPY setup.py . 
COPY README.md .
# RUN python -m .venv venv && \
#   . .venv/bin/activate
RUN pip3 install -r requirements.txt
RUN python setup.py install
RUN chmod u+x ./entrypoint.sh
ENTRYPOINT ["./entrypoint.sh"]

# NOTES
# --no-cache-dir
# RUN python -m venv .venv && \
#   . .venv/bin/activate
# RUN python3 -m pip install -r requirements.txt
# RUN python -m pip install -e .


#RUN rm -rf *.egg-info __pycache__/ .venv || true
# RUN python3 -m .venv venv && \
# This prevents Python from writing out pyc files
# ENV PYTHONDONTWRITEBYTECODE 1
# This keeps Python from buffering stdin/stdout
# ENV PYTHONUNBUFFERED 1
