# R&D Portfolio Intelligence Dashboard

A FastAPI + PostgreSQL analytics backend for R&D portfolio KPIs, project health monitoring, resource utilization, forecasting, and Power BI consumption.

## Dashboard Previews

![Executive Dashboard](docs/images/executive-dashboard.jpg)

![Resource & Forecast Dashboard](docs/images/forecast-dashboard.jpg)

## Key Features

- **Portfolio CRUD & Ingestion**: Manage R&D projects via REST endpoints or bulk-upload CSV/Excel files (`/upload`).
- **KPI & Health Engine**: Real-time computation of status distribution, department project counts, budget vs. actual spend, and completion trends.
- **Resource & Utilization Analytics**: Track team utilization, resource allocation, and department performance.
- **Forecasting**: Project-level and portfolio-wide expected budget consumption and completion date forecasting.
- **Power BI Ready**: Clean, filterable JSON endpoints designed for direct Power BI Web connector ingestion.

## Tech Stack

- **Backend**: FastAPI, SQLAlchemy, Pydantic
- **Database**: PostgreSQL (with SQLite support for local testing)
- **Containerization**: Docker & Docker Compose

## Quick Start

### Local Setup

```bash
python -m venv .venv
.\.venv\Scripts\activate
pip install -r requirements.txt
cp .env.example .env
uvicorn app.main:app --reload
```

### Docker Setup

```bash
docker-compose up --build
```

Once running, interactive API documentation is available at `http://localhost:8000/docs`.

## API & Power BI Setup

All dashboard and KPI endpoints accept optional query parameters: `department`, `project_status`, `priority`, `manager`, and `year`.

| Endpoint | Method | Purpose | Power BI Connector Setup |
| :--- | :--- | :--- | :--- |
| `/projects` | `GET` | List projects with optional filters & pagination | **Get Data → Web** → `http://localhost:8000/projects` |
| `/kpi` | `GET` | Portfolio-wide KPI summary | **Get Data → Web** → `http://localhost:8000/kpi` |
| `/dashboard/executive` | `GET` | Executive KPIs payload | **Get Data → Web** → `http://localhost:8000/dashboard/executive` |
| `/dashboard/health` | `GET` | Status distribution, budget vs. actual, completion trends | **Get Data → Web** → `http://localhost:8000/dashboard/health` |
| `/dashboard/resources` | `GET` | Team utilization, resource allocation, department performance | **Get Data → Web** → `http://localhost:8000/dashboard/resources` |
| `/dashboard/forecast` | `GET` | Expected budget consumption & completion dates | **Get Data → Web** → `http://localhost:8000/dashboard/forecast` |
| `/filters` | `GET` | Distinct filter values (`departments`, `statuses`, `priorities`, `managers`, `years`) | Use as slicer/parameter source in Power Query |
| `/upload` | `POST` | Bulk ingest CSV/Excel project data | N/A (data ingestion endpoint) |

### Connecting Power BI Desktop

1. Start the API server (`uvicorn app.main:app --host 0.0.0.0 --port 8000` or `docker-compose up`).
2. Open **Power BI Desktop** → **Get Data** → **Web**.
3. Enter the endpoint URL (e.g., `http://localhost:8000/dashboard/health`).
4. In **Power Query Editor**, convert the returned JSON record/list to a table, expand columns, and set data types.
5. Repeat for `/dashboard/executive`, `/dashboard/resources`, and `/dashboard/forecast`, then click **Close & Apply**.

## Project Structure

```text
├── app/
│   ├── core/          # Config and database setup
│   ├── models/        # SQLAlchemy models
│   ├── routers/       # FastAPI route handlers
│   ├── schemas/       # Pydantic schemas
│   └── services/      # Ingestion, KPI engine, and forecasting logic
├── data/              # Sample/upload data directory
├── docs/images/       # Dashboard preview images
├── scripts/           # Utility scripts
├── tests/             # Test suite
├── docker-compose.yml
├── Dockerfile
├── LICENSE
└── requirements.txt
```

## License

This project is licensed under the [MIT License](LICENSE).
