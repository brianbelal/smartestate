# AGENTS.md

## Project shape
- Django real-estate app (`Django` deps in `pyproject.toml`); project module is
  `smartestate/` with root entrypoint `manage.py`.
- Top-level Django apps live at repo root: `config/`, `listings/`, `broker/`,
  `pages/`, `rest/` (mounted in `smartestate/urls.py`). `config` has no URL
  module; it provides singleton site config/context processors.
- Domain split: `listings` owns property/listing models and listing/search
  views; `broker` owns contacts/seekings/matchings and matching/search
  utilities (`broker/utils.py`). `rest/` exposes DRF endpoints (`/rest/...`)
  using `rest.utils.se_exception_handler`.

## Commands (from README / compose / Dockerfile)
- Local dev: `pip install .` then `cp .env.example .env`,
  `python manage.py migrate`, `python manage.py createsuperuser`,
  `python manage.py runserver`.
- Tests (Django test runner): `python manage.py test` (all). Focused examples:
  `python manage.py test listings`,
  `python manage.py test broker.tests.TestSearch.test_filter_search_listing`.
- Docker dev stack: `docker compose up --build` (uses root
  `docker-compose.yml`; MySQL 8.3 + web on `http://localhost:8000`, runs
  `migrate` then `runserver`; credentials are local/insecure by design).
- Docker image build runs `python manage.py collectstatic --noinput`
  (`Dockerfile`); keep settings/static collection working in build context.

## Repo-specific gotchas
- Settings are env-driven via `environs` (`smartestate/settings.py`); default
  DB is SQLite (`django.db.backends.sqlite3`) unless `DATABASE_*` env vars
  point to MySQL. `mysqlclient` is a required dependency in `pyproject.toml`
  (README notes system packages needed for MySQL builds).
- `modeltranslation` must stay before `django.contrib.admin` in
  `INSTALLED_APPS`; supported languages are en/de/fr/es/it. Translation assets
  live in app `locale/` dirs.
- Static/media handling is nonstandard: WhiteNoise middleware is an intentional
  workaround for static files; media is served via `static()` in `DEBUG` and a
  manual `serve` route when not `DEBUG` (see `smartestate/urls.py` TODO).
- `config.Config` behaves as a singleton (`save()` forces `pk=id=1`); homepage
  reads `Config.objects.get_or_create()` and template/context depend on config
  values.
- Cookie consent (`django-cookie-consent`) affects the homepage: cookie
  bar/JS/status/accept-decline markup appears only when pending cookie groups
  exist (see `smartestate/tests.py`, README setup note).
- When bumping release version, keep `pyproject.toml` `[project].version`,
  `smartestate/settings.py` `VERSION`, and `Dockerfile` `LABEL version` in
  sync.
- No repo-local lint/format/typecheck/CI config was found; use targeted
  `python manage.py test` runs for verification.
