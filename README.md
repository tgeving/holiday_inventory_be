# Holiday Inventory — Backend API (`holiday_inventory_be`)

A Python + FastAPI + PostgreSQL backend API for managing Holiday Inventory data (`bins`, `categories`, `collections`, `items`, `locations`, and `themes`).

---

## What This Repo Does

* Exposes REST endpoints, validates request/response payloads, and configures CORS for the Vite frontend (`app/main.py` and `app/routers/*.py`).
* Separates business logic and SQL queries from HTTP route handlers (`app/services/*.py` and `app/database.py`).
* Owns the PostgreSQL schema (`db/db_table_creation.sql`) and seed data (`db/db_data_insert.sql`) as the single source of truth for local development and GitHub Actions CI.
* Provides isolated backend service unit tests via Pytest (`tests/unit/`).

---

## Architecture

```mermaid
flowchart TB
    FE["holiday_inventory_fe<br/>(Vite + TypeScript)"] -->|REST API :8001| Main["app/main.py<br/>(FastAPI + CORS)"]
    QA["qa-automation<br/>(Pytest API Suite)"] -->|API Tests| Main

    subgraph Backend ["holiday_inventory_be"]
        Main --> Routers["app/routers/<br/>bins, categories, collections,<br/>items, locations, themes"]
        Routers --> Services["app/services/<br/>Business Logic & SQL"]
        Services --> DBConn["app/database.py<br/>(psycopg)"]
    end

    DBConn -->|SQL| DB[("PostgreSQL<br/>holiday_inventory")]

    subgraph DBInit ["Single Source of Truth"]
        Schema["db/db_table_creation.sql"] --> DB
        Seed["db/db_data_insert.sql"] --> DB
    end
```

---

## Requirements & Prerequisites

* **Python:** `3.12+` with `pip`
* **PostgreSQL:** `16+`
* **Git:** Required on `PATH`
* **Python Packages (`requirements.txt`):** `psycopg2-binary`, `psycopg[binary]`, `fastapi`, `uvicorn`, `pytest`, `httpx`, `requests`, and `python-dotenv`
  *(Note: `fastapi` and `uvicorn` are installed individually instead of `fastapi[standard]` to avoid `PyYAML` wheel build errors on newer Python versions on Windows.)*

---

## Setup & Installation

```bash
# 1. Clone the repository
git clone [https://github.com/tgeving/holiday_inventory_be.git](https://github.com/tgeving/holiday_inventory_be.git)
cd holiday_inventory_be

# 2. (Recommended) Create and activate a Python virtual environment
python -m venv .venv
# Windows PowerShell:
.\.venv\Scripts\Activate.ps1
# macOS / Linux:
# source .venv/bin/activate

# 3. Install Python dependencies
pip install -r requirements.txt

# 4. Create .env with your PostgreSQL connection settings
cat <<'EOF' > .env
DB_USER=postgres
DB_HOST=localhost
DB_NAME=holiday_inventory
DB_PASSWORD=your_password_here
DB_PORT=5432
EOF

# 5. Initialize PostgreSQL (schema first, then seed data)
psql -U postgres -d holiday_inventory -f db/db_table_creation.sql
psql -U postgres -d holiday_inventory -f db/db_data_insert.sql
```

---

## Configuration

### Environment Variables (`.env`)

| Variable | Required? | Default / Example | Purpose |
| :--- | :--- | :--- | :--- |
| `DB_USER` | Yes | `postgres` | PostgreSQL username. |
| `DB_HOST` | Yes | `localhost` | PostgreSQL host address. |
| `DB_NAME` | Yes | `holiday_inventory` | Target PostgreSQL database name. |
| `DB_PASSWORD` | Yes | `your_password_here` | PostgreSQL user password. |
| `DB_PORT` | Yes | `5432` | PostgreSQL port. |

---

## How to Run It

### Start the FastAPI Development Server

```bash
uvicorn app.main:app --reload
```

* **API Base URL:** `http://127.0.0.1:8000`
* **Interactive API Docs (Swagger UI):** `http://127.0.0.1:8000/docs`
* *(GitHub Actions runs Uvicorn on port `8001`.)*

### Run Backend Unit Tests

```bash
pytest -v tests/unit
```

### API & E2E Regression Tests

API and Playwright E2E regression tests are maintained in the separate `qa-automation` repository.

---

## Folder Structure

```text
holiday_inventory_be/
├── app/
│   ├── __init__.py
│   ├── database.py           # PostgreSQL connection handling
│   ├── main.py               # Initializes FastAPI, CORS, and routers
│   ├── routers/
│   │   ├── bins.py
│   │   ├── categories.py
│   │   ├── collections.py
│   │   ├── items.py
│   │   ├── locations.py
│   │   └── themes.py
│   └── services/
│       ├── bins_service.py
│       ├── categories_service.py
│       ├── collections_service.py
│       ├── item_service.py
│       ├── locations_service.py
│       └── themes_service.py
├── db/
│   ├── db_table_creation.sql # Database schema creation
│   └── db_data_insert.sql    # Seed data for local & CI runs
├── tests/
│   └── unit/
│       └── test_item_service.py
├── .env
├── .gitignore
├── pytest.ini
├── README.md
└── requirements.txt
```