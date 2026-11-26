# ORBITA

Multi-source Earth observation workspace: one search over Earth Search, Copernicus CDSE, Microsoft
Planetary Computer, OpenAerialMap and NASA GIBS, with scene inspection, raster index analysis and
managed downloads.

## Stack

- `apps/api` — FastAPI + async SQLAlchemy, Alembic, Celery worker, pytest/ruff.
- `apps/web` — Next.js 15 (App Router), React 19, Tailwind 4, TanStack Query, MapLibre.
- `docker-compose.yml` — PostGIS 16, Redis, SeaweedFS (S3-compatible), API, Celery worker, web.

See docs/KNOWN_GAPS.md for verified, unfixed defects (object storage reads anonymously).

## Local development

```powershell
# backend
cd apps/api
python -m venv .venv; .\.venv\Scripts\pip install -r requirements.lock; .\.venv\Scripts\pip install -e . --no-deps
$env:JWT_SECRET="dev-secret-change-me-please-32-chars-min"
$env:DATABASE_URL="sqlite+aiosqlite:///./var/orbita.db"
$env:AUTO_CREATE_TABLES="true"
.\.venv\Scripts\uvicorn app.main:app --reload --port 8000

# web
npm install
npm run dev:web
```

Copy `.env.example` to `.env` for the full variable list. Set `ADMIN_EMAIL` and `ADMIN_PASSWORD`
(min 10 characters) to seed an administrator on first start.

## Full stack

```powershell
Copy-Item .env.example .env
# Edit .env: set JWT_SECRET (32+ random chars). Optional: ADMIN_EMAIL / ADMIN_PASSWORD to seed an admin.

docker compose up --build        # first build: a few minutes
docker compose ps                # wait until postgres/redis/storage/api are healthy
```

- Web: `http://localhost:3000`
- API: `http://localhost:8000` (`/docs` for OpenAPI)
- Object storage (S3 API): `http://localhost:9000` (SeaweedFS; bucket `orbita` created on first start)

On first start the API container runs `alembic upgrade head`, seeds the provider catalog, then
serves. The browser talks to `http://localhost:8000` and fetches download files from
`http://localhost:9000` (presigned, path-style), so keep both ports reachable.

Common commands:

```powershell
docker compose logs -f api        # API logs
docker compose logs -f worker     # Celery job logs
docker compose down               # stop, keep data
docker compose down -v            # stop and delete Postgres/SeaweedFS volumes
```

TLS deployment: set `APP_ENV=production`, `COOKIE_SECURE=true`, `API_URL`/`WEB_URL`/`CORS_ORIGINS`
and `STORAGE_PUBLIC_ENDPOINT` to the public HTTPS hosts, then put a reverse proxy (nginx/Caddy)
in front of ports 3000 and 8000.

## Checks

```powershell
cd apps/api; .\.venv\Scripts\python.exe -m pytest -q; .\.venv\Scripts\python.exe -m ruff check app tests
npm run typecheck --workspace apps/web
npm run lint --workspace apps/web
npm run test --workspace apps/web
npm run build --workspace apps/web
```

## Docs

- `docs/REPOSITORY_AUDIT.md` — inventory, provider matrix, deviations
- `docs/IMPLEMENTATION_PLAN.md` — phases and open follow-ups
- `docs/DEVELOPMENT_PROGRESS.md` — verified results per check
- `DESIGN_SYSTEM.md` — tokens and component rules
