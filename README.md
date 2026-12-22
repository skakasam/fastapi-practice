# fastapi-practice

A practice Rent-A-Room application using FastAPI

Run the development server from the project root. It enables automatic reload
and defaults to the local configuration:

```powershell
uv sync
uv run app
```

Run without automatic reload using the production configuration:

```powershell
uv run app-prod
```

## Configuration

`APP_ENV` selects the non-secret YAML configuration in
`app/configs/local.yaml` or `app/configs/prod.yaml`. The `app` command defaults
to `local`; `app-prod` defaults to `prod`. An explicitly set `APP_ENV` takes
precedence over either command's default:

```powershell
$env:APP_ENV = "prod"
uv run app-prod
```

YAML controls the app title, SQLAlchemy query logging, and app log level.
Invalid environment names, missing YAML files, and invalid settings fail
explicitly. Settings are cached for the process lifetime, so restart after
changing configuration.

For local secrets, copy `.env.example` to `.env` and set `APP_DATABASE_URL` if
needed. `.env` is ignored by Git and is loaded only in the local environment;
it cannot select `APP_ENV`. Process environment variables take precedence
over `.env`. In production, supply secrets through the deployment environment
or a secrets manager rather than a `.env` file.

`APP_DATABASE_URL` must be an async SQLAlchemy URL using an installed driver.
If it is not set, both environments use the existing `db/app.db` SQLite
database; configure a suitable database explicitly for production. Local SQL
query logging is enabled by default and may include sensitive query values;
production query logging is disabled by default.
