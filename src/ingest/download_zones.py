from pathlib import Path

import duckdb
import httpx

output_dir = Path("data/bronze")
output_dir.mkdir(parents=True, exist_ok=True)
csv_file = output_dir / "taxi_zone_lookup.csv"
parquet_file = output_dir / "taxi_zones.parquet"

url = "https://d37ci6vzurychx.cloudfront.net/misc/taxi_zone_lookup.csv"

print("Downloading NYC Taxi Zone lookup...")
response = httpx.get(url, follow_redirects=True, timeout=30.0)
response.raise_for_status()
csv_file.write_bytes(response.content)

# Convert CSV -> Parquet so all Bronze files share one clean format
duckdb.sql(
    f"COPY (SELECT * FROM read_csv_auto('{csv_file.as_posix()}')) "
    f"TO '{parquet_file.as_posix()}' (FORMAT PARQUET)"
)

print(f"Saved zones to: {parquet_file}")
duckdb.sql(f"SELECT * FROM '{parquet_file.as_posix()}' LIMIT 5").show()
