# Flask template

A skeleton for Flask web applications with the same structure as the Dong App.
It contains an index page and a health check, and no features of its own.

## Tech Stack

- **Backend**: Python 3.14, Flask 3.x, Flask-SQLAlchemy, Flask-Migrate, Flask-Babel
- **Database**: SQLite (development) · PostgreSQL via psycopg 3 (production)
- **Frontend**: Jinja templates, CSS (mobile first)
- **Deployment**: Docker, Gunicorn (port 8743), GitHub Actions CI/CD

## Project Structure

```
app/
  __init__.py        Application factory, extensions, /health
  models.py          Database models
  main/              "main" blueprint (routes in views.py)
  templates/         base.html layout and index.html
  static/css/        Stylesheet
  translations/      Babel catalogs
migrations/          Alembic migrations (Flask-Migrate)
requirements/        common, dev, test and prod dependencies
tests/               unit/ and integration/ tests (pytest)
config.py            Development, testing and production configuration
run.py               Entry point and CLI commands
boot.sh, Dockerfile  Production startup and image
```

## Local Development Setup

```bash
python -m venv .venv
source .venv/bin/activate          # Windows (PowerShell): .venv\Scripts\Activate.ps1
pip install -r requirements/dev.txt
cp .env.example .env               # then set FLASK_CONFIG and SECRET_KEY
flask db upgrade
pybabel compile -d app/translations
flask run
```

The app is available at <http://127.0.0.1:5000/>. In development, the SQLite
database `dev.db` is used unless `DATABASE_URL` is set.

## Extending the Template

- **Pages**: add routes to `app/main/views.py` and templates that extend `base.html`.
- **Models**: add them to `app/models.py`, then run `flask db migrate -m "..."` and `flask db upgrade`.
- **Translations**: wrap texts in `_()`, then run:
  ```bash
  pybabel extract -F babel.cfg -o messages.pot .
  pybabel update -i messages.pot -d app/translations
  # edit the .po files, then
  pybabel compile -d app/translations
  ```

## Running Tests

```bash
pip install -r requirements/test.txt
flask test                  # all tests
flask test --unit           # unit tests only
flask test --integration    # integration tests only
flask test --coverage       # with coverage report
```

## Environment Variables

| Variable | Required | Description |
|---|---|---|
| `SECRET_KEY` | Yes | Flask session signing key — use a long random string |
| `FLASK_APP` | Yes | Entry point — set to `run.py` |
| `FLASK_CONFIG` | No | Config profile: `development` (default), `testing`, `production` |
| `POSTGRES_HOST` | Production* | PostgreSQL host |
| `POSTGRES_PORT` | No | PostgreSQL port (default `5432`) |
| `POSTGRES_DB` | Production* | Database name |
| `POSTGRES_USER` | Production* | Database user |
| `POSTGRES_PASSWORD` | Production* | Database password (special characters are escaped automatically) |
| `POSTGRES_SSLMODE` | No | libpq `sslmode`, e.g. `require` |
| `DATABASE_URL` | No | Full PostgreSQL URL (`postgresql://...`); overrides the `POSTGRES_*` variables. Only PostgreSQL is accepted in production. |

\* In production, either `DATABASE_URL` or all starred `POSTGRES_*` variables must be set; SQLite is not permitted.

## Docker & Production

`boot.sh` applies migrations and then starts Gunicorn on port **8743**.

```bash
docker build -t flask-app:latest .
docker run -p 8743:8743 \
  -e SECRET_KEY=<secret> \
  -e POSTGRES_HOST=<host> \
  -e POSTGRES_DB=<db-name> \
  -e POSTGRES_USER=<db-user> \
  -e POSTGRES_PASSWORD=<db-pass> \
  flask-app:latest
```

## CI/CD Pipeline

The workflows in `.github/workflows/` are turned off by the `.disabled` postfix.
To turn one on, remove the postfix so the file name ends in `.yml` again.

| Workflow | Trigger | Jobs |
|---|---|---|
| `develop.yml` | Push to `develop` | `test` → `build-snapshot` (tagged `develop` + version snapshot) |
| `docker-publish.yml` | PR merge to `main` or manual dispatch | Build & push versioned release image to GHCR |
