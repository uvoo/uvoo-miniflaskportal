# Install

Prepare environment.
```
source ./prep-env.sh
```

Setting flask environment variables.
```
export FLASK_APP=portal
export FLASK_ENV=development
export SQLALCHEMY_TRACK_MODIFICATIONS=True
export FLASK_RUN_PORT=4000
```

If you haven't already, initialize database. See Migrations.

Run Flask example.
```
flask run --host=0.0.0.0 --port=4000
```

# Database

## Add Role and Database

Create role and db with role as owner
```
create-db.sh
```

Drop database then create role and db with role as owner
```
create-db.sh drop
```

## Migrations

Migrations are handled by Alembic through Flask-Migrate. This repo already
includes a baseline migration, so do not run `flask db init`.

Apply migrations:
```
flask db upgrade
```

After model changes:
```
flask db migrate
flask db upgrade 
```

# Containers

Run the local stack from this directory:

```
cp .env.example .env
docker compose up --build
```

The app listens on `http://localhost:8080` by default. Compose provides local
Postgres and Redis services.

Deploy to Kubernetes with the chart in `charts/portal`:

```
helm upgrade --install portal ./charts/portal
```

Set real image, database, JWT, and secret values through `values.yaml`, `--set`,
or `secret.existingSecret`.

# Running in Production

## Use gunicorn

* http://docs.gunicorn.org/en/stable/deploy.html
* https://www.digitalocean.com/community/tutorials/how-to-serve-flask-applications-with-gunicorn-and-nginx-on-ubuntu-18-04

```
gunicorn -w 2 -b 0.0.0.0:8080 'portal:app'
```

As an alternative, you could use uwsgi or python waitress.

##

You could also add to __init__.py
```
if __name__ == '__main__':
   app.run(port=5001, host='0.0.0.0')
```
and start python3 demoportal/__init__.py
but should use the the flask run for development and gunicorn for production.

## Configure NGINX

#  References

* http://flask.pocoo.org/docs/1.0/cli/
* http://flask.pocoo.org/docs/dev/deploying/wsgi-standalone/

# Updating changes 

* Make code changes
* If making changes in models run `flask db migrate` and then git add migrations folder.
* CI script then will use deploy-update.sh to actually update live server.
