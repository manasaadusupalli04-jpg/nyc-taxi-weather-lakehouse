SELECT
    ROW_NUMBER() OVER () AS trip_id,
    t.vendor_id,
    t.pickup_datetime,
    t.dropoff_datetime,
    t.pickup_hour,
    t.pickup_location_id,
    pu.borough AS pickup_borough,
    pu.zone_name AS pickup_zone,
    t.dropoff_location_id,
    dz.borough AS dropoff_borough,
    dz.zone_name AS dropoff_zone,
    t.passenger_count,
    t.trip_distance,
    t.trip_duration_minutes,
    t.fare_amount,
    t.tip_amount,
    t.total_amount,
    t.airport_fee,
    t.cbd_congestion_fee,
    w.temperature_c,
    w.precipitation_mm,
    w.is_precipitating
FROM {{ ref('stg_taxi_trips') }} AS t
LEFT JOIN {{ ref('stg_taxi_zones') }} AS pu
    ON t.pickup_location_id = pu.location_id
LEFT JOIN {{ ref('stg_taxi_zones') }} AS dz
    ON t.dropoff_location_id = dz.location_id
LEFT JOIN {{ ref('stg_weather') }} AS w
    ON t.pickup_hour = w.weather_hour