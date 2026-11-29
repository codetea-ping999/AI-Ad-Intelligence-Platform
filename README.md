# CodeTea Ad Intelligence Platform

AI-assisted ad operations for independent developers, publishers and small teams. **Phase 0** is a runnable, cookieless, contextual ad-serving prototype. It has no real-money bidding, ad-platform write integrations, user profiling, or autonomous spend changes.

## Implemented

- FastAPI ad selection for active placements and approved creatives in the same contextual category
- HMAC-signed 24-hour event tokens, idempotent impressions and clicks, safe destination validation
- Minimal browser ES-module SDK with visible-ad tracking and conspicuous `広告` label
- API-key-protected aggregate campaign metrics (development-only administrator API)
- Organization-aware relational schema, Alembic migration, deterministic seed, contract and functional tests
- Docker Compose for PostgreSQL + API; SQLite is supported for local tests/demo

## Quick start (Python, no Docker)

Python 3.12+ is recommended.

```bash
python -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements-dev.txt
export AD_TRACKING_SECRET="$(python -c 'import secrets; print(secrets.token_hex(32))')"
export AD_ADMIN_API_KEY="$(python -c 'import secrets; print(secrets.token_hex(32))')"
export AD_DATABASE_URL='sqlite:///./ad-platform-dev.db'
export PYTHONPATH=apps/api
alembic upgrade head
python -m app.seed
uvicorn app.main:app --reload
```

API docs: <http://localhost:8000/docs> · OpenAPI endpoint: <http://localhost:8000/openapi.json>

In a second shell at the repository root:

```bash
python -m http.server 3000
```

Open <http://localhost:3000/examples/demo.html>. The SDK calls `GET /v1/serve`, displays an approved ad, and records an impression only after the container is at least 50% visible for one second (illustrative definition, not certified viewability measurement).

```bash
curl 'http://localhost:8000/v1/serve?placement_key=demo-sidebar'
```

To see aggregate campaign metrics, use the `campaign_id` inserted into the database by the seed process (or query it with a DB client), and pass `X-Admin-API-Key`. Never expose this key in a browser app.

## Docker Compose

```bash
cp .env.example .env
# Replace all REPLACE_WITH_* values with cryptographically random secrets first.
docker compose up -d --build
docker compose exec api alembic upgrade head
docker compose exec api python -m app.seed
```

Database is accessible to the API on the internal Compose network. API is bound to local loopback port 8000. Serve the demo page with the Python HTTP command above.

## Tests

```bash
python -m pytest apps/api/tests -q
alembic upgrade head
alembic current
```

Running the migration against your configured database is a **write operation**; use a disposable database for migration tests. CI performs an upgrade/downgrade smoke test against a dedicated SQLite database.

## Repository layout

```text
apps/api/app/        FastAPI API and demo seeder
apps/api/tests/      API tests
packages/ad-sdk/     Native browser SDK (ES module)
examples/            Browser demo
migrations/          Alembic schema history
docs/                Requirements, design, OpenAPI contract, security, roadmap
.github/workflows/   CI
```

## Important scope and safety limits

This is an **MVP prototype**, not a production-ready advertising network. The public serve/tracking routes have no fraud-resistant accounting or rate limit, the admin metrics key is not a substitute for multi-tenant RBAC, and the random ad selection is not an optimization algorithm. Do not connect real ad spend, invoice customers, or deploy publicly without the requirements in [`docs/security.md`](docs/security.md). No AI makes external changes in this phase.

## Next phase

See [`docs/roadmap.md`](docs/roadmap.md) for advertiser/publisher CRUD + RBAC, AI drafting/recommendations, experiments, aggregate reporting, platform adapters and gated spend controls.
