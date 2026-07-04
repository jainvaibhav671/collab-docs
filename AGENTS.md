# collab-docs — AGENTS.md

## Environment

- **Python**: 3.12 (`.python-version`)
- **Dep management**: `uv add <pkg>` / `uv add --dev <pkg>`. Lockfile: `uv.lock`.
- **Run commands**: `uv run <cmd>` (e.g. `uv run python src/manage.py`, `uv run mypy src`).
- **VCS**: Sapling (`.sl/`) with a git bridge to `github.com/jainvaibhav671/pulse-notify.git`.

## Setup

```sh
uv sync                 # install all deps (prod + dev)
uv run python src/manage.py migrate
```

Before committing, run in order:
```sh
uv run ruff check src/  # lint
uv run mypy src         # typecheck
```

No configs exist for ruff or mypy yet — they default to `pyproject.toml`.

## Codebase conventions

- **Django 6.0.6** with **DRF 3.17.1**, **simplejwt**, **drf-spectacular**, **pydantic-settings**.
- Use **class-based views**. Use **serializers** wherever data crosses app boundaries.
- Register new apps as `<package_name>` in `INSTALLED_APPS` (e.g. `"auth"`, not `"src.auth"`).
- Use `utils.env` for env variables (a `pydantic-settings` `BaseSettings` model lives there).
- Keep apps **isolated** — no cross-app imports of models or logic. Prefer idempotent functions.
- `AUTH_USER_MODEL = "auth.User"` — uses Django's built-in User + `UserProfile` via post_save signal.
- Custom auth app uses `label = "accounts"` in `AppConfig` to avoid clash with `django.contrib.auth`.

## Apps

| Directory | Package name | Purpose |
|---|---|---|
| `src/auth/` | `auth` | Authentication / user management |
| `src/fp_monitor/` | `flight_price_monitor` | Flight price monitoring engine |

Auth app is wired (register/login endpoints). `fp_monitor` is wired (alerts list/deactivate, flight price mock).

## Project structure

```
src/
  manage.py
  collab_docs/       # Django project package (settings, urls, wsgi, asgi)
  auth/              # auth app
  core/              # core app
```

## Quirks / gotchas

- `auth.middleware.JWTAuthMiddleware` exempts `/api/auth/`, `/api/flights/`, `/api/schema/`, `/api/docs/` from auth — other apps registering under `/api/` get free JWT protection.
- `auth` app uses `AppConfig.label = "accounts"` — run `makemigrations accounts` (not `makemigrations auth`).
- `REST_FRAMEWORK` defaults to `JWTAuthentication` + `IsAuthenticated`. Public endpoints must opt out with `authentication_classes = []` and `permission_classes = []`.
- `django.contrib.auth` (built-in) and `auth` (custom app) are separate. The custom app is registered as `"auth"` in `INSTALLED_APPS`.
