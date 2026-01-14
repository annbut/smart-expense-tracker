# Smart Expense Tracker — FastAPI + Postgres + Alembic + Swagger + Dashboard UI

Full-stack project showing practical experience with:
**FastAPI**, **PostgreSQL**, **SQLAlchemy**, **Alembic migrations**, **OpenAPI/Swagger**, **Docker Compose**, and a clean **single-file UI dashboard**.

## Features

### Transactions (CRUD)
- Create transaction: `POST /transactions`
- List transactions: `GET /transactions`
- Update transaction: `PATCH /transactions/{id}`
- Delete transaction: `DELETE /transactions/{id}`

### Analytics
- Summary (total + breakdown by category): `GET /transactions/summary`
  - Optional filters: `date_from`, `date_to`, `category`
- Time series chart (day/month): `GET /transactions/timeseries`
  - Optional filters: `date_from`, `date_to`, `category`
  - Required parameter: `granularity=day|month`
  - (Depending on implementation) optional: `by_category=false`

### Developer utility
- Seed demo data: `POST /dev/seed` (button in UI)

### UI
- Readable dashboard pages/tabs (vanilla HTML/CSS/JS)
- Transactions table + edit/delete
- Summary table by category
- Time series chart (Chart.js)
- CSV export (client-side)

### Docs
- Swagger UI: `/docs`
- OpenAPI JSON: `/openapi.json`

---

## Tech Stack
- Python 3.11
- FastAPI + Uvicorn
- PostgreSQL 16
- SQLAlchemy
- Pydantic
- Alembic
- Docker + Docker Compose
- HTML/CSS/JS + Chart.js

---

2) Open in browser
UI: http://localhost:8000/
Swagger: http://localhost:8000/docs

3) Seed demo data
From UI: click Seed demo data
Or from Swagger: call POST /dev/seed

4) Alembic

Typical flow:
1. Change SQLAlchemy models
2. Autogenerate migration:
docker-compose exec api alembic revision --autogenerate -m "describe change"
3. Apply migration:
docker-compose exec api alembic upgrade head
