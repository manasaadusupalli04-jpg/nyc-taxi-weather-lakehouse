from pathlib import Path

import duckdb

db_path = Path("data/warehouse.duckdb")
bronze_dir = Path("data/bronze")

# Connect to (or create) our local DuckDB warehouse file
con = duckdb.connect(db_path.as_posix())

# Create the 'bronze' schema to keep raw tables organized
con.execute("CREATE SCHEMA IF NOT EXISTS bronze;")

# Load all 3 Parquet files idempotently (re-running will not create duplicates)
con.execute(
    f"""
    CREATE OR REPLACE TABLE bronze.raw_taxi_trips AS
    SELECT * FROM read_parquet('{(bronze_dir / "yellow_tripdata_2025-01.parquet").as_posix()}');
    """
)
con.execute(
    f"""
    CREATE OR REPLACE TABLE bronze.raw_weather AS
    SELECT * FROM read_parquet('{(bronze_dir / "nyc_weather_2025-01.parquet").as_posix()}');
    """
)
con.execute(
    f"""
    CREATE OR REPLACE TABLE bronze.raw_taxi_zones AS
    SELECT * FROM read_parquet('{(bronze_dir / "taxi_zones.parquet").as_posix()}');
    """
)

# Verify row counts inside the warehouse
for table in ["raw_taxi_trips", "raw_weather", "raw_taxi_zones"]:
    count = con.execute(f"SELECT COUNT(*) FROM bronze.{table}").fetchall()[0][0]
    print(f"bronze.{table}: {count:,} rows")

con.close()
print(f"\nWarehouse saved to: {db_path}")
