"""Download and verify NYC Taxi Zone shapefile boundaries."""

import zipfile
from pathlib import Path

import duckdb
import httpx

shp_dir = Path("data/bronze/taxi_zones_shp")
shp_dir.mkdir(parents=True, exist_ok=True)
zip_path = shp_dir / "taxi_zones.zip"

url = "https://d37ci6vzurychx.cloudfront.net/misc/taxi_zones.zip"

print("Downloading NYC Taxi Zone boundaries...")
response = httpx.get(url, follow_redirects=True, timeout=60.0)
response.raise_for_status()
zip_path.write_bytes(response.content)

with zipfile.ZipFile(zip_path, "r") as zf:
    zf.extractall(shp_dir)

shp_file = next(shp_dir.rglob("taxi_zones.shp"))
con = duckdb.connect()
con.execute("INSTALL spatial;")
con.execute("LOAD spatial;")
con.execute("SET geometry_always_xy = true;")

sample = con.execute(
    f"""
    SELECT
        LocationID,
        zone,
        LEFT(ST_AsGeoJSON(ST_Transform(geom, 'EPSG:2263', 'EPSG:4326')), 120) AS geo_preview
    FROM ST_Read('{shp_file.as_posix()}')
    LIMIT 3
    """
).fetchall()

for row in sample:
    print(row)
print(f"Shapefile ready at: {shp_file}")
