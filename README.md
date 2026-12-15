# Flask Notes API

[![CI](https://github.com/KrzWit/flask-notes-api/actions/workflows/ci.yml/badge.svg)](https://github.com/KrzWit/flask-notes-api/actions/workflows/ci.yml)
![Python](https://img.shields.io/badge/python-3.11%20%7C%203.12%20%7C%203.13-3776AB?logo=python&logoColor=white)
![Flask](https://img.shields.io/badge/flask-3.1-000000?logo=flask)
[![Coverage gate](https://img.shields.io/badge/coverage-%E2%89%A590%25%20enforced-brightgreen)](#testing-strategy)
[![Ruff](https://img.shields.io/endpoint?url=https://raw.githubusercontent.com/astral-sh/ruff/main/assets/badge/v2.json)](https://github.com/astral-sh/ruff)
![OpenAPI](https://img.shields.io/badge/OpenAPI-3.0-6BA539?logo=openapiinitiative&logoColor=white)
[![Docker](https://img.shields.io/badge/image-ghcr.io-2496ED?logo=docker&logoColor=white)](https://github.com/KrzWit/flask-notes-api/pkgs/container/flask-notes-api)
[![License: MIT](https://img.shields.io/badge/license-MIT-yellow.svg)](LICENSE)

A REST API for notes, built as a small but **production-shaped** service: it has validated input, interactive OpenAPI docs, a test suite with an enforced coverage gate, a hardened Docker image, and a CI/CD pipeline that runs API tests against the real container before publishing it.

> The API itself is intentionally simple. The focus is on **how it is tested, packaged and shipped**.

---

## Highlights

| Area | What's inside |
|---|---|
| **API** | Full CRUD (`GET` / `POST` / `PUT` / `PATCH` / `DELETE`), case-insensitive search, sorting, pagination with an `X-Pagination` header |
| **Validation** | Marshmallow schemas: required fields, length limits, type checks, unknown and read-only fields rejected, whitespace trimmed. Every error returns the same JSON shape |
| **Docs** | OpenAPI 3 spec generated from code, served as Swagger UI at **`/docs`** |
| **QA** | 57 pytest tests (unit + API level, parametrized edge cases), ≥ 90 % coverage enforced, OpenAPI spec validated in tests, Postman collection run by Newman in CI |
| **DevOps** | Multi-stage Docker image running as a non-root user, `HEALTHCHECK`, gunicorn, docker compose with a persistent volume, GitHub Actions → GHCR, Dependabot, pre-commit |

## Tech stack

Python 3.12 · Flask 3 · flask-smorest (OpenAPI) · SQLAlchemy 2 · SQLite · Marshmallow · gunicorn · pytest · Ruff · Docker · GitHub Actions · Postman / Newman

---

## Quick start

### Option 1: Docker (recommended)

```bash
docker compose up --build -d
```

- API: <http://localhost:8000>
- Swagger UI: <http://localhost:8000/docs>

Notes are stored in the `notes-data` volume, so they survive restarts.

Or pull the prebuilt image from GitHub Container Registry:

```bash
docker run -p 8000:8000 ghcr.io/krzwit/flask-notes-api:latest
```

### Option 2: Local Python

```bash
make install     # creates .venv and installs dev dependencies
make run         # dev server with auto-reload on http://localhost:5000
```

<details>
<summary>Without <code>make</code> (e.g. Windows)</summary>

```bash
python -m venv .venv
.venv\Scripts\activate            # macOS/Linux: source .venv/bin/activate
pip install -r requirements-dev.txt
flask --app notes_api run --debug
```
</details>

Run `make help` to list all available commands.

---

## API reference

Full interactive documentation is available at **`/docs`**, and the raw spec at `/openapi.json`.

| Method | Endpoint | Description | Success |
|---|---|---|---|
| `GET` | `/health` | Service and database status | `200` (`503` if the DB is down) |
| `GET` | `/notes` | List notes: search, sort, paginate | `200` |
| `POST` | `/notes` | Create a note | `201` + `Location` header |
| `GET` | `/notes/{id}` | Get one note | `200` |
| `PUT` | `/notes/{id}` | Replace a note (both fields required) | `200` |
| `PATCH` | `/notes/{id}` | Update some fields | `200` |
| `DELETE` | `/notes/{id}` | Delete a note | `204` |

### Note object

```json
{
  "id": 1,
  "title": "Shopping list",
  "content": "Milk, eggs, coffee",
  "created_at": "2026-12-15T10:00:00Z",
  "updated_at": "2026-12-15T10:00:00Z"
}
```

`title`: 1–200 characters. `content`: 1–10 000 characters. Leading and trailing whitespace is trimmed. Timestamps are ISO 8601 in UTC.

### Query parameters for `GET /notes`

| Param | Values | Default |
|---|---|---|
| `q` | Text to search for in the title and content. Case-insensitive; `%` and `_` are matched literally | none |
| `sort` | `created_at` \| `updated_at` \| `title` | `created_at` |
| `order` | `asc` \| `desc` | `desc` |
| `page` | ≥ 1 | `1` |
| `page_size` | 1–100 | `20` |

Pagination metadata is returned in a response header:

```
X-Pagination: {"total": 25, "total_pages": 2, "first_page": 1, "last_page": 2, "page": 1, "next_page": 2}
```

### Errors

Every error uses the same JSON shape:

```json
{
  "code": 422,
  "status": "Unprocessable Entity",
  "errors": { "json": { "title": ["Length must be between 1 and 200."] } }
}
```

| Code | When |
|---|---|
| `404` | The note does not exist |
| `405` | The endpoint does not support this method |
| `422` | Validation failed: missing or invalid fields, unknown fields, bad query params |
| `503` | The health check cannot reach the database |

### Examples

```bash
# create
curl -i -X POST http://localhost:8000/notes \
  -H "Content-Type: application/json" \
  -d '{"title": "First note", "content": "Hello!"}'

# search + sort + paginate
curl "http://localhost:8000/notes?q=hello&sort=title&order=asc&page=1&page_size=10"

# partial update
curl -X PATCH http://localhost:8000/notes/1 \
  -H "Content-Type: application/json" \
  -d '{"content": "Updated"}'

# delete
curl -X DELETE http://localhost:8000/notes/1
```

You can also use the ready-made requests:
- [`requests.http`](requests.http) for the VS Code *REST Client* extension or the JetBrains HTTP Client
- [`postman/flask-notes-api.postman_collection.json`](postman/flask-notes-api.postman_collection.json): import it into Postman

---

## Testing strategy

```bash
make test       # pytest + coverage (fails below 90 %)
make lint       # ruff lint + format check
make api-test   # Postman collection via Newman against a running API
```

| Layer | Tool | What it checks |
|---|---|---|
| API / integration | pytest + Flask test client, in-memory SQLite | CRUD flows, status codes, headers (`Location`, `X-Pagination`), timestamps |
| Validation edge cases | `pytest.mark.parametrize` | Missing, empty, whitespace-only, `null`, wrong-type, too-long, unknown and read-only fields; boundary values; non-JSON bodies |
| Search, sorting, pagination | pytest | Case-insensitive matching, literal `%` and `_`, stable ordering, non-overlapping pages, invalid params → `422` |
| Failure modes | `monkeypatch` | The health check returns `503` when the database fails |
| Contract | `openapi-spec-validator` | The generated OpenAPI spec is valid and documents every endpoint |
| Smoke / E2E on the container | Postman + Newman | 9 requests and 21 assertions against the **built Docker image**, including response-time checks |

Each test builds a fresh application with its own in-memory database, so tests are isolated and can run in any order.

---

## CI/CD pipeline

[`.github/workflows/ci.yml`](.github/workflows/ci.yml) runs on every push and pull request:

```mermaid
flowchart LR
    A[Push / PR] --> B[Lint<br/>ruff check + format]
    A --> C[Tests<br/>Python 3.11 · 3.12 · 3.13<br/>coverage ≥ 90 %]
    B --> D[Docker build<br/>BuildKit + GHA cache]
    C --> D
    D --> E[Run container<br/>wait for HEALTHCHECK]
    E --> F[Non-root check]
    F --> G[Newman API tests<br/>against the container]
    G -->|main only| H[Push image to GHCR<br/>:latest + :sha]
```

- JUnit reports (pytest and Newman) and `coverage.xml` are uploaded as artifacts.
- The coverage table is written to the job summary.
- The image is published only after it passes the API tests.
- Dependabot keeps pip packages, GitHub Actions and the Docker base image up to date every week.

---

## Configuration

| Variable | Default | Description |
|---|---|---|
| `DATABASE_URL` | `sqlite:///notes.db` (local) · `sqlite:////data/notes.db` (Docker) | SQLAlchemy database URL |
| `PORT` | `8000` | Port that gunicorn listens on |
| `WEB_CONCURRENCY` | `1` | Number of gunicorn worker processes. SQLite allows only one writer at a time; raise this only with a server database |
| `GUNICORN_THREADS` | `4` | Threads per worker |
| `LOG_LEVEL` | `info` | gunicorn log level |

## Docker image

- **Multi-stage build**: the build tools stay out of the final image.
- **Runs as an unprivileged user** (`uid 10001`). CI checks this.
- **`HEALTHCHECK`** calls `/health`, which also checks the database connection.
- **gunicorn** serves the app instead of the Flask dev server. Access logs go to stdout.
- **`/data` volume** for the SQLite file.
- OCI labels link the image back to this repository.

---

## Project structure

```
flask-notes-api/
├── notes_api/
│   ├── __init__.py        # app factory: create_app()
│   ├── config.py          # env-based configuration and OpenAPI settings
│   ├── extensions.py      # SQLAlchemy + flask-smorest instances
│   ├── models.py          # Note model
│   ├── schemas.py         # validation and serialization (Marshmallow)
│   ├── routes.py          # /notes endpoints
│   └── health.py          # /health endpoint
├── tests/                 # pytest suite (57 tests)
├── postman/               # Postman collection (run by Newman in CI)
├── requests.http          # ready-made HTTP requests
├── wsgi.py                # gunicorn entry point
├── gunicorn.conf.py
├── Dockerfile             # multi-stage, non-root, healthcheck
├── docker-compose.yml
├── Makefile
├── pyproject.toml         # ruff, pytest and coverage config
└── .github/
    ├── workflows/ci.yml
    └── dependabot.yml
```

## Roadmap

- [ ] Alembic database migrations
- [ ] PostgreSQL service in docker compose
- [ ] Authentication (API key or JWT)
- [ ] Tags and filtering by tag
- [ ] Load testing with k6 or Locust

## License

[MIT](LICENSE) © KrzWit
