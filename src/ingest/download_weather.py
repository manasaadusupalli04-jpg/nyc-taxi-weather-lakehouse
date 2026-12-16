from pathlib import Path

import duckdb
import httpx
import pyarrow as pa
import pyarrow.parquet as pq

# 1. Where we will save the raw weather file
output_dir = Path("data/bronze")
output_dir.mkdir(parents=True, exist_ok=True)
output_file = output_dir / "nyc_weather_2025-01.parquet"

# 2. Free Open-Meteo Weather API (no API key needed!)
url = "https://archive-api.open-meteo.com/v1/archive"
params = {
    "latitude": 40.7128,
    "longitude": -74.0060,
    "start_date": "2025-01-01",
    "end_date": "2025-01-31",
    "hourly": "temperature_2m,precipitation,rain,snowfall,wind_speed_10m",
    "timezone": "America/New_York",
}

print("Fetching Jan 2025 NYC weather from Open-Meteo API...")
response = httpx.get(url, params=params, timeout=30.0)
response.raise_for_status()

# 3. Convert the JSON response into a Parquet file
hourly_data = response.json()["hourly"]
table = pa.table(hourly_data)
pq.write_table(table, output_file)

print(f"Saved {table.num_rows} hourly weather rows to: {output_file}")
duckdb.sql(f"SELECT * FROM '{output_file}' LIMIT 5").show()
