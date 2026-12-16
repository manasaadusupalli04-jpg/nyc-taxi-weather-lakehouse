SELECT
    trip_id,
    trip_distance,
    total_amount
FROM {{ ref('fct_trips') }}
WHERE trip_distance <= 0
   OR total_amount <= 0