SELECT
    CAST(time AS TIMESTAMP) AS weather_hour,
    temperature_2m AS temperature_c,
    precipitation AS precipitation_mm,
    rain AS rain_mm,
    snowfall AS snowfall_cm,
    wind_speed_10m AS wind_speed_kmh,
    (precipitation > 0 OR snowfall > 0) AS is_precipitating
FROM {{ source('bronze', 'raw_weather') }}
WHERE time IS NOT NULL