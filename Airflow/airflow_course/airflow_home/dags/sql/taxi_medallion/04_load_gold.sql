CREATE TABLE IF NOT EXISTS gold.taxi_daily_metrics (

    pickup_date DATE PRIMARY KEY,

    total_trips BIGINT,

    total_passengers BIGINT,

    total_revenue NUMERIC,

    total_tips NUMERIC,

    average_trip_distance NUMERIC,

    average_trip_duration NUMERIC,

    average_revenue_per_trip NUMERIC,

    average_speed_mph NUMERIC,

    revenue_per_mile NUMERIC,

    updated_at TIMESTAMPTZ

);


INSERT INTO gold.taxi_daily_metrics (

    pickup_date,

    total_trips,

    total_passengers,

    total_revenue,

    total_tips,

    average_trip_distance,

    average_trip_duration,

    average_revenue_per_trip,

    average_speed_mph,

    revenue_per_mile,

    updated_at

)

SELECT

    pickup_date,

    COUNT(*),

    SUM(passenger_count),

    ROUND(SUM(total_amount)::NUMERIC, 2),

    ROUND(SUM(tip_amount)::NUMERIC, 2),

    ROUND(AVG(trip_distance)::NUMERIC, 2),

    ROUND(AVG(trip_duration_minutes), 2),

    ROUND(AVG(total_amount)::NUMERIC, 2),

    ROUND(AVG(average_speed_mph), 2),

    ROUND(
        (
            SUM(total_amount)
            / NULLIF(SUM(trip_distance), 0)
        )::NUMERIC,
        2
    ),

    CURRENT_TIMESTAMP

FROM silver.yellow_taxi_cleaned

GROUP BY pickup_date

ON CONFLICT (pickup_date)

DO UPDATE SET

    total_trips = EXCLUDED.total_trips,

    total_passengers = EXCLUDED.total_passengers,

    total_revenue = EXCLUDED.total_revenue,

    total_tips = EXCLUDED.total_tips,

    average_trip_distance =
        EXCLUDED.average_trip_distance,

    average_trip_duration =
        EXCLUDED.average_trip_duration,

    average_revenue_per_trip =
        EXCLUDED.average_revenue_per_trip,

    average_speed_mph =
        EXCLUDED.average_speed_mph,

    revenue_per_mile =
        EXCLUDED.revenue_per_mile,

    updated_at = EXCLUDED.updated_at;


DELETE FROM gold.taxi_daily_metrics AS gold

WHERE NOT EXISTS (

    SELECT 1

    FROM silver.yellow_taxi_cleaned AS silver

    WHERE silver.pickup_date = gold.pickup_date

);


ANALYZE gold.taxi_daily_metrics;
