from pathlib import Path

import httpx

# 1. Folder where raw (untouched) data is saved
output_dir = Path("data/bronze")
output_dir.mkdir(parents=True, exist_ok=True)
output_file = output_dir / "yellow_tripdata_2025-01.parquet"

# 2. Official NYC Taxi link (January 2025)
url = "https://d37ci6vzurychx.cloudfront.net/trip-data/yellow_tripdata_2025-01.parquet"

# 3. Download the file safely in small pieces
print("Downloading NYC Taxi data...")
with httpx.stream("GET", url, follow_redirects=True, timeout=120.0) as response:
    response.raise_for_status()
    with open(output_file, "wb") as f:
        for chunk in response.iter_bytes():
            f.write(chunk)

print(f"Done! Saved to: {output_file}")
