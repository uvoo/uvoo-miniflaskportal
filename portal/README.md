# Portal Application

This is the main Flask application for the portal demo.

## Setup & Running

### Local Development (without Docker)

1. **Dependencies**: Install the required packages.
    ```bash
    pip install -r requirements.txt
    ```

2. **Configuration**: Create a `config.yaml` or use environment variables.
   The app expects Postgres and Redis to be reachable.
    ```bash
    export FLASK_APP=portal
    flask run --port=8080
    ```

### Docker Compose (Recommended)

```bash
cp .env.example .env
docker compose up --build
```

The app listens on `http://localhost:8080` by default.

## Database & Migrations

Migrations are handled via Flask-Migrate. See the [Migration Guide](../docs/MIGRATIONS.md) for details.

To upgrade the database manually:

```bash
flask db upgrade
```

Do not use `db.create_all()` for runtime schema creation. Update models and add
an Alembic migration instead.

## Password Reset

Password reset email is disabled unless `SMTP_HOST`, `SMTP_USERNAME`, and
`SMTP_PASSWORD` are set. Optional `SMTP_FROM` and `SMTP_PORT` can customize the
sender and relay port.

## Project Structure

- `portal/`: Python package containing the app.
- `migrations/`: Alembic migration scripts.
- `static/`: Frontend assets (CSS, JS, Images).
- `templates/`: Jinja2 HTML templates.
- `charts/`: Helm chart for Kubernetes deployment.

## Production Deployment

The `Dockerfile` uses `gunicorn` by default when `APP_GUNICORN=true`.

```bash
gunicorn -w 2 -b 0.0.0.0:8080 'portal:app'
```

For more details on production setup, see the standard Flask/Gunicorn documentation.
