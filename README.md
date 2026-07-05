# Collab Docs

A collaborative document API built with Django REST Framework. Users belong to
**workspaces**, create **documents** (with versioned history, threaded comments,
and tags), and manage per-workspace and per-document membership. Every create/update
is recorded in an **audit log**, and requests are timed by a logging middleware.

## Architecture

Two Django apps under `src/`:

- **`accounts`** — identity & organisation: `UserData` (profile), `Workspace`,
  `WorkspaceMember`, `UserInvitation`, plus auth (`register`/`login`/`me`) and the
  workspace permission classes.
- **`core`** — documents domain: `Document`, `DocumentVersion`, `Comment`,
  `DocumentMember`, `Tag`, `AuditLog`, plus the request-logging and JWT middleware.

`core` depends on `accounts` (documents nest under workspaces, and reuse the
workspace-owner permission helper); the dependency is one-directional.

All primary keys are UUIDs. Enums use `TextChoices`. Cross-app foreign keys use
string references (`"accounts.Workspace"`).

## Tech stack

Django 6, Django REST Framework, `djangorestframework-simplejwt` (JWT auth),
`drf-nested-routers` (nested routing), `drf-spectacular` (OpenAPI schema/Swagger),
SQLite (default). Dependencies are managed with [uv](https://docs.astral.sh/uv/).

## Setup

```bash
# 1. Install dependencies (uv reads pyproject.toml / uv.lock)
uv sync
#    or, with plain pip:
#    pip install -r requirements.txt

# 2. (optional) configure environment
cp .env.example .env      # edit as needed; defaults work for local dev

# 3. Apply migrations
uv run python src/manage.py migrate

# 4. Run the dev server
uv run python src/manage.py runserver
```

Configuration (`SECRET_KEY`, `DEBUG`, `ALLOWED_HOSTS`) is read from the environment
with development defaults — see `.env.example`.

## API

Base path: `/api/`. All routes except `/api/auth/*`, `/api/schema/`, `/api/docs/`
require an `Authorization: Bearer <access_token>` header.

- **Auth**: `POST /api/auth/register/`, `POST /api/auth/login/`, `GET|PUT|PATCH /api/me/`
- **Workspaces**: `/api/workspaces/` (+ `/{id}/stats/`), nested
  `/api/workspaces/{id}/members/`
- **Invitations**: `/api/invitations/`
- **Documents**: `/api/workspaces/{id}/documents/` (+ `/{id}/summary/`, `/{id}/tags/`),
  nested `.../documents/{id}/versions/`, `.../comments/`, `.../members/`
- **Tags**: `/api/tags/` · **Audit log**: `/api/audit-logs/` (read-only)
- **Schema / docs**: `/api/schema/`, `/api/docs/` (Swagger UI)

List endpoints support query-param filtering (e.g. `?title=...`, `?status=...`,
`?search=...`, date ranges, `?role=...`).

## Tests & type-checking

```bash
cd src
uv run python manage.py test          # full suite (69 tests)
uv run python manage.py test accounts # per app
uv run mypy src                       # from repo root
```
