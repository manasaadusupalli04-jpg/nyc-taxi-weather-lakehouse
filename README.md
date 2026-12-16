# NYC Taxi & Weather Data Lakehouse

An end-to-end Data Engineering project that builds a **Medallion Architecture lakehouse** using Python, Parquet, DuckDB, and dbt. It processes over 3.47 million NYC Yellow Taxi records, integrates hourly weather data, and delivers analytical insights through an interactive 3D mobility dashboard.

## Project Overview

This project demonstrates a complete ELT workflow:

- Ingest NYC Yellow Taxi trip data from the NYC Taxi & Limousine Commission (TLC).
- Collect hourly historical weather data using the Open-Meteo API.
- Ingest NYC taxi-zone reference and geographical data.
- Clean, validate, and quarantine invalid records.
- Store analytical data in DuckDB.
- Transform Bronze data into Silver and Gold models using dbt.
- Perform automated data-quality tests.
- Visualize mobility patterns through an interactive MapLibre dashboard.

## Architecture

```mermaid
flowchart TD
    A[NYC TLC Taxi Parquet] --> D[Python Ingestion]
    B[Open-Meteo Weather API] --> D
    C[NYC Taxi Zone Data] --> D

    D --> E[Bronze Layer]
    E --> F[Data Cleaning and Validation]
    F --> G[Silver Layer]
    F --> H[Quarantine Invalid Records]

    G --> I[DuckDB Warehouse]
    I --> J[dbt Staging Models]
    J --> K[dbt Gold Marts]

    K --> L[Business Analysis]
    K --> M[Interactive Map Dashboard]
    K --> N[dbt Data Quality Tests]
```

## Technology Stack

| Technology | Purpose |
|---|---|
| Python | Data ingestion, transformation, orchestration |
| Parquet | Columnar data storage |
| DuckDB | Analytical data warehouse |
| dbt Core | SQL transformations and data testing |
| dbt-duckdb | DuckDB integration for dbt |
| Pandas / PyArrow | Data processing |
| Open-Meteo API | Historical weather ingestion |
| GeoPandas / Shapefile | Taxi-zone geographical processing |
| MapLibre GL JS | Interactive mobility visualization |
| Pytest | Automated Python testing |
| Ruff | Linting and code formatting |

## Medallion Architecture

**Bronze Layer**
- Stores ingested taxi, weather, and taxi-zone reference data.
- Preserves source data in Parquet format.
- Loads raw datasets into DuckDB.

**Silver Layer**
- Cleans and validates taxi trip records.
- Handles invalid fare amounts and trip distances.
- Separates rejected records into a quarantine dataset.
- Uses dbt staging models to prepare structured data.

**Gold Layer**

The analytical warehouse contains three primary dbt models:

| Model | Description |
|---|---|
| `fct_trips` | Cleaned taxi trip fact table |
| `dim_zones` | Taxi-zone geographical dimension |
| `dim_weather_hourly` | Hourly weather dimension |

## Data Quality Results

Processing results from the NYC Yellow Taxi dataset:

| Metric | Result |
|---|---:|
| Original records | 3,475,226 |
| Valid Silver records | 3,252,514 |
| Quarantined records | 222,712 |
| Records accounted for | 3,475,226 |
| Hourly weather records | 744 |
| Taxi zones in Gold | 265 |

**Quarantine reasons:**

- Invalid fare amount: 130,460 records
- Invalid trip distance: 90,201 records

The pipeline accounts for all original records, with invalid records separated instead of silently discarded.

Automated dbt tests validate uniqueness and non-null constraints on important model columns.

## Interactive Dashboard

The project includes an interactive 3D NYC mobility map built with MapLibre GL JS.

Dashboard file: `dashboard/nyc_mobility_map.html`

The dashboard provides a geographical view of NYC taxi-zone activity and supports exploration of mobility patterns.

## Project Structure

```text
nyc-taxi-lakehouse/
│
├── dashboard/
│   └── nyc_mobility_map.html
│
├── dbt_project/
│   ├── models/
│   │   ├── staging/
│   │   └── marts/
│   └── dbt_project.yml
│
├── src/
│   ├── ingest/
│   ├── load/
│   ├── dashboard/
│   ├── dbt_project/
│   ├── analyze_gold.py
│   └── config.py
│
├── tests/
│   └── test_warehouse.py
│
├── .env.example
├── .gitignore
├── pyproject.toml
└── run_pipeline.py
```

## Installation and Setup

### Prerequisites

- Python 3.11 or later
- Git
- Internet connection for data ingestion

### 1. Clone the repository

```bash
git clone <YOUR_GITHUB_REPOSITORY_URL>
cd nyc-taxi-lakehouse
```

### 2. Create a virtual environment

```powershell
python -m venv .venv
```

### 3. Activate the environment

```powershell
.\.venv\Scripts\Activate.ps1
```

### 4. Install dependencies

```powershell
python -m pip install --upgrade pip
python -m pip install -e ".[dev,dbt]"
```

### 5. Configure environment variables

```powershell
Copy-Item .env.example .env
```

The default configuration uses NYC coordinates and stores the warehouse in `data/warehouse.duckdb`.

### 6. Configure dbt

Copy the example profile:

```powershell
Copy-Item .\dbt_project\profiles.yml.example .\dbt_project\profiles.yml
```

The profile uses a local DuckDB database. No external database credentials are required.

## Running the Pipeline

Run the complete ingestion, loading, transformation, and testing workflow:

```powershell
python run_pipeline.py
```

The pipeline executes:

1. Taxi trip ingestion
2. Weather ingestion
3. Taxi-zone lookup ingestion
4. Bronze warehouse loading
5. dbt Silver and Gold transformations
6. dbt data-quality tests

## Business Analysis

Run analytical queries against the Gold warehouse:

```powershell
python src/analyze_gold.py
```

The analysis includes taxi demand patterns, busiest pickup hours, fare trends, trip distances, and zone-level summaries.

## Building the Interactive Map

Download the taxi-zone geographical boundaries:

```powershell
python src/ingest/download_zone_shapes.py
```

Build the dashboard:

```powershell
python src/dashboard/build_map.py
```

Open it in your browser:

```powershell
start dashboard/nyc_mobility_map.html
```

## Running Tests

Run automated tests:

```powershell
python -m pytest tests/ -v
```

Run Ruff linting:

```powershell
ruff check src tests run_pipeline.py
```

Check formatting:

```powershell
ruff format --check src tests run_pipeline.py
```

## Data Sources

- NYC Taxi & Limousine Commission: https://www.nyc.gov/site/tlc/about/tlc-trip-record-data.page
- Open-Meteo Historical Weather API: https://open-meteo.com/en/docs/historical-weather-api
- NYC Taxi Zone Reference Data: https://www.nyc.gov/site/tlc/about/tlc-trip-record-data.page

## Key Engineering Concepts Demonstrated

- End-to-end ELT pipeline development
- Medallion