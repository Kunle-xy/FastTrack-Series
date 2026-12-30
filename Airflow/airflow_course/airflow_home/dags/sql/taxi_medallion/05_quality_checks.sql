SELECT

    (
        SELECT COUNT(*)
        FROM bronze.yellow_taxi_raw
    ) AS bronze_count,

    (
        SELECT COUNT(*)
        FROM silver.yellow_taxi_cleaned
    ) AS silver_count,

    (
        SELECT COALESCE(SUM(total_trips), 0)
        FROM gold.taxi_daily_metrics
    ) AS gold_trip_count,

    (
        SELECT COALESCE(SUM(total_amount), 0)
        FROM silver.yellow_taxi_cleaned
    ) AS silver_revenue,

    (
        SELECT COALESCE(SUM(total_revenue), 0)
        FROM gold.taxi_daily_metrics
    ) AS gold_revenue;
