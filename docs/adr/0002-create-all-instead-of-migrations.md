# 2. Create tables at startup instead of migrations

**Status:** Accepted

## Context
The schema has one version and there is no existing data to migrate.

## Decision
Call SQLAlchemy's `create_all()` at startup. It creates missing tables and never changes existing ones.

## Alternatives
Alembic migrations.

## Consequences
- No migration files or tooling.
- Changing a model needs a fresh database (`docker compose down -v`).
- Switch to Alembic as soon as the schema changes after the first deploy.
