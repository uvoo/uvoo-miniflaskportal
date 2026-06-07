# portal-demo

Small Flask portal example with local Docker Compose and a matching Helm chart.

I tried to boil this down as much as possible. Create for learning flask and portal architecture.

Licensed under the Apache License, Version 2.0. See [LICENSE](LICENSE).

## Quick Start - Run Locally

```sh
cd portal
cp .env.example .env
docker compose up --build
```

Open [http://localhost:8080](http://localhost:8080) and register a user.

## Project Structure

- `portal/`: The core Flask application.
- `docs/`: Detailed documentation (Migrations, etc.).
- `ci.py`: Smoke tests for auth and navigation.

## Documentation

- [Database Migrations](docs/MIGRATIONS.md)

## Development

Run the auth/menu smoke test from the repo root while the Compose stack is up:

```sh
python3 ci.py
```

Run repository checks:

```sh
make check
```

The Compose stack starts the portal, Postgres, and Redis. Local defaults are
development-only; change `SECRET_KEY`, `CLIENT_TOKEN`, and JWT values before
using anything outside a throwaway environment.

Password reset email is disabled unless `SMTP_HOST`, `SMTP_USERNAME`, and
`SMTP_PASSWORD` are configured.

## Kubernetes

Build and publish the image, then deploy the chart with your real image and
external service settings:

```sh
helm upgrade --install portal ./portal/charts/portal \
  --set image.repository=registry.example.com/portal-flask \
  --set image.tag=0.0.1 \
  --set database.host=postgres.example.com \
  --set database.password='change-me' \
  --set app.secretKey='change-me' \
  --set app.clientToken='change-me' \
  --set jwt.privateKey='change-me' \
  --set jwt.publicKey='change-me'
```

For production, prefer `secret.existingSecret` instead of passing secrets on the
command line.

## Releases

Release tags publish a GHCR image through GitHub Actions:

```sh
make release VERSION=v0.1.0
```

The release target requires a clean working tree, runs `make check`, creates an
annotated tag, and pushes the tag. Images are published as
`ghcr.io/<owner>/<repo>`.
