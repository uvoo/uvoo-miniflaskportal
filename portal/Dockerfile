# FROM python:alpine
# FROM python:slim-buster
# FROM python:slim-buster
FROM python:buster
WORKDIR /app
# RUN apt-get install -y pkg-config libsystemd-dev libsystemd-dev libpq-dev python3-dev postgresql curl jq
RUN apt-get update 
RUN apt-get install -y libpq-dev curl
# This prevents Python from writing out pyc files
# ENV PYTHONDONTWRITEBYTECODE 1
# This keeps Python from buffering stdin/stdout
# ENV PYTHONUNBUFFERED 1
COPY . /app
#RUN rm -rf *.egg-info __pycache__/ venv || true

# RUN python3 -m venv venv && \
#  source venv/bin/activate && \
RUN  pip3 install -U pip wheel && \
  pip3 install -e .
# flask db init  # Only run on initial
# flask db migrate  # Only use after updating models
# flask db upgrade
# psql -a -f sql/seed-data.sql
# RUN pip install -r requirements.txt
# RUN ./prep-env.sh 
# CMD ["python", "main.py"]

# CMD ["flask", "run", "-h", "0.0.0.0"]
RUN chmod u+x ./entrypoint.sh
ENTRYPOINT ["./entrypoint.sh"]
