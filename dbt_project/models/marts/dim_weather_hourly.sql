SELECT
    weather_hour,
    temperature_c,
    precipitation_mm,
    rain_mm,
    snowfall_cm,
    wind_speed_kmh,
    is_precipitating
FROM {{ ref('stg_weather') }}