# Database Migrations

This project uses [Alembic](https://alembic.sqlalchemy.org/) via [Flask-Migrate](https://flask-migrate.readthedocs.io/) to manage database schema changes.

The app no longer uses `db.create_all()` at runtime. The database schema is
owned by the migration files in `portal/migrations/versions/`.

## General Workflow

1. **Modify models**: Update SQLAlchemy models in `portal/portal/models.py`.
2. **Generate or write a migration**: Create a new migration script in
   `portal/migrations/versions/`.
    ```bash
    cd portal
    flask db migrate -m "Description of changes"
    ```
3. **Review the migration**: Alembic autogenerate is a starting point, not a
   guarantee. Check table names, column types, indexes, defaults, and downgrade.
4. **Apply the migration**: Update the database schema.
    ```bash
    cd portal
    flask db upgrade
    ```

Keep model definitions and migrations in sync. Models describe the desired app
state; migrations describe how an existing database moves to that state.

## Example: Adding a `foo` column to the `User` table

### 1. Update the Model

In `portal/portal/models.py`, add the new column to the `User` class:

```python
class User(UserMixin, db.Model):
    __tablename__ = 'users'
    id = db.Column(db.Integer, primary_key=True)
    # ... existing fields ...
    foo = db.Column(db.String(128))  # New column
```

### 2. Generate the Migration

Run this from the `portal` directory with the app configured to reach a
development database:

```bash
flask db migrate -m "add foo column to users"
```

### 3. Verify the Migration Script

A new file will be created in `portal/migrations/versions/`. It should look like this:

```python
def upgrade():
    op.add_column('users', sa.Column('foo', sa.String(length=128), nullable=True))

def downgrade():
    op.drop_column('users', 'foo')
```

### 4. Apply the Change

```bash
flask db upgrade
```

## Running Migrations in Docker

The Compose entrypoint runs `flask db upgrade` automatically on startup when
`DB_UPDATE=true`, which is the default in `docker-compose.yml`.

To apply migrations manually against the running Compose stack:

```bash
cd portal
docker compose exec portal flask db upgrade
```

Avoid generating migrations with `docker compose exec portal flask db migrate`
unless you also copy the generated file back out of the container. This Compose
setup does not bind-mount the source tree, so generated files can be left only in
the container filesystem.

## Baseline

The current baseline migration is `40346d48db35`. The historical head
`5567cad8ccd2` is kept as a no-op compatibility migration on top of that
baseline.
