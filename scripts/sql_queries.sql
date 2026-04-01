-- Peak demand by hour
SELECT
    hour,
    COUNT(*) AS trip_count
FROM uber_trips
GROUP BY hour
ORDER BY trip_count DESC;

-- Demand by weekday
SELECT
    weekday_num,
    weekday,
    COUNT(*) AS trip_count
FROM uber_trips
GROUP BY weekday_num, weekday
ORDER BY weekday_num;

-- Fare and distance trend by city
SELECT
    city,
    COUNT(*) AS trip_count,
    ROUND(AVG(fare_amount), 2) AS avg_fare,
    ROUND(AVG(distance_km), 2) AS avg_distance_km,
    ROUND(AVG(fare_per_km), 2) AS avg_fare_per_km
FROM uber_trips
GROUP BY city
ORDER BY trip_count DESC;

-- Monthly demand trend
SELECT
    month,
    COUNT(*) AS trip_count,
    ROUND(AVG(fare_amount), 2) AS avg_fare
FROM uber_trips
GROUP BY month
ORDER BY month;

-- Peak vs non-peak comparison
SELECT
    peak_hour,
    COUNT(*) AS trip_count,
    ROUND(AVG(fare_amount), 2) AS avg_fare,
    ROUND(AVG(distance_km), 2) AS avg_distance_km,
    ROUND(AVG(trip_duration), 2) AS avg_trip_duration_min
FROM uber_trips
GROUP BY peak_hour
ORDER BY peak_hour DESC;

-- Top pickup zones (rounded coordinates)
SELECT
    city || ' | ' || ROUND(pickup_lat, 2) || ', ' || ROUND(pickup_lng, 2) AS pickup_zone,
    COUNT(*) AS trip_count
FROM uber_trips
GROUP BY pickup_zone
ORDER BY trip_count DESC
LIMIT 15;
