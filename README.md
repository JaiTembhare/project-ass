# Customer Data Pipeline

A 3-service Docker pipeline: Flask mock server → FastAPI ingestion → PostgreSQL.

## Prerequisites

- Docker Desktop (running)
- Docker Compose v2+

## Quick Start

```bash
# Clone / enter project root
cd project-root

# Build and start all services
docker-compose up -d --build

# Wait ~15s for all services to be healthy, then test:
```

## Testing the Services

### Flask Mock Server (port 5000)

```bash
# Health check
curl http://localhost:5000/api/health

# List customers (paginated)
curl "http://localhost:5000/api/customers?page=1&limit=5"

# Get single customer
curl http://localhost:5000/api/customers/CUST001
```

### FastAPI Pipeline Service (port 8000)

```bash
# Ingest all data from Flask → PostgreSQL
curl -X POST http://localhost:8000/api/ingest

# List customers from DB (paginated)
curl "http://localhost:8000/api/customers?page=1&limit=5"

# Get single customer from DB
curl http://localhost:8000/api/customers/CUST001
```

## Project Structure

```
project-root/
├── docker-compose.yml
├── README.md
├── mock-server/
│   ├── app.py                  # Flask REST API
│   ├── data/customers.json     # 22 customer records
│   ├── Dockerfile
│   └── requirements.txt
└── pipeline-service/
    ├── main.py                 # FastAPI app + endpoints
    ├── database.py             # SQLAlchemy engine + session
    ├── models/
    │   └── customer.py         # Customer ORM model
    ├── services/
    │   └── ingestion.py        # Fetch + upsert pipeline
    ├── Dockerfile
    └── requirements.txt
```

## Service Details

| Service          | Port | Description                          |
|------------------|------|--------------------------------------|
| postgres         | 5432 | PostgreSQL 15 database               |
| mock-server      | 5000 | Flask API serving customer JSON data |
| pipeline-service | 8000 | FastAPI ingestion + query service    |

## API Reference

### Flask Mock Server

| Method | Endpoint                  | Description                        |
|--------|---------------------------|------------------------------------|
| GET    | /api/health               | Health check                       |
| GET    | /api/customers            | Paginated list (`page`, `limit`)   |
| GET    | /api/customers/{id}       | Single customer or 404             |

### FastAPI Pipeline Service

| Method | Endpoint                  | Description                        |
|--------|---------------------------|------------------------------------|
| GET    | /api/health               | Health check                       |
| POST   | /api/ingest               | Fetch from Flask → upsert into DB  |
| GET    | /api/customers            | Paginated list from DB             |
| GET    | /api/customers/{id}       | Single customer from DB or 404     |

## Notes

- The pipeline uses upsert logic (`ON CONFLICT DO UPDATE`) so re-running `/api/ingest` is idempotent.
- Database tables are auto-created on pipeline-service startup.
- Healthchecks ensure services start in the correct order.
