import duckdb

parquet_path = "data/bronze/yellow_tripdata_2025-01.parquet"

# 1. Count how many rows are inside
row_count = duckdb.sql(f"SELECT COUNT(*) FROM '{parquet_path}'").fetchall()[0][0]
print(f"Total taxi trips in Jan 2025: {row_count:,}")

# 2. Show all column names and their data types
print("\nColumns:")
duckdb.sql(f"DESCRIBE SELECT * FROM '{parquet_path}'").show()

# 3. Show the first 5 trips
print("\nFirst 5 rows:")
duckdb.sql(f"SELECT * FROM '{parquet_path}' LIMIT 5").show()
