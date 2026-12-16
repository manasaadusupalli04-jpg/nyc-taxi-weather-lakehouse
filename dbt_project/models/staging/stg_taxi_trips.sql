SELECT
    VendorID AS vendor_id,
    tpep_pickup_datetime AS pickup_datetime,
    tpep_dropoff_datetime AS dropoff_datetime,
    DATE_TRUNC('hour', tpep_pickup_datetime) AS pickup_hour,
    PULocationID AS pickup_location_id,
    DOLocationID AS dropoff_location_id,
    COALESCE(passenger_count, 1) AS passenger_count,
    trip_distance,
    payment_type,
    fare_amount,
    tip_amount,
    total_amount,
    COALESCE(Airport_fee, 0) AS airport_fee,
    COALESCE(cbd_congestion_fee, 0) AS cbd_congestion_fee,
    DATEDIFF('minute', tpep_pickup_datetime, tpep_dropoff_datetime) AS trip_duration_minutes
FROM {{ source('bronze', 'raw_taxi_trips') }}
WHERE tpep_pickup_datetime >= '2025-01-01'
  AND tpep_pickup_datetime < '2025-02-01'
  AND tpep_dropoff_datetime > tpep_pickup_datetime
  AND trip_distance > 0
  AND total_amount > 0
  AND PULocationID IS NOT NULL
  AND DOLocationID IS NOT NULL