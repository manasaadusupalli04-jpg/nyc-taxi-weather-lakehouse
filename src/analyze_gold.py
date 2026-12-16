import duckdb

con = duckdb.connect("data/warehouse.duckdb", read_only=True)

print("=== Top 5 Busiest NYC Pickup Zones (Jan 2025) ===")
con.sql("""
    SELECT
        pickup_borough,
        pickup_zone,
        COUNT(*) AS total_trips,
        ROUND(AVG(total_amount), 2) AS avg_total_usd
    FROM main_gold.fct_trips
    GROUP BY pickup_borough, pickup_zone
    ORDER BY total_trips DESC
    LIMIT 5
""").show()

print("=== Weather Impact on Taxi Rides ===")
con.sql("""
    SELECT
        is_precipitating AS rain_or_snow,
        COUNT(*) AS total_trips,
        ROUND(AVG(trip_distance), 2) AS avg_miles,
        ROUND(AVG(tip_amount), 2) AS avg_tip_usd,
        ROUND(AVG(total_amount), 2) AS avg_total_usd
    FROM main_gold.fct_trips
    GROUP BY is_precipitating
    ORDER BY is_precipitating
""").show()

con.close()
