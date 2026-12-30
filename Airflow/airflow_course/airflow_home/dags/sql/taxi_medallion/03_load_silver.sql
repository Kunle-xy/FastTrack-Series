DROP TABLE IF EXISTS silver.yellow_taxi_cleaned;


CREATE TABLE silver.yellow_taxi_cleaned AS

SELECT

    "index" AS trip_id,

    "VendorID" AS vendor_id,

    tpep_pickup_datetime AS pickup_datetime,

    tpep_dropoff_datetime AS dropoff_datetime,

    tpep_pickup_datetime::DATE AS pickup_date,

    -- Preserve valid passenger counts

    CASE

        WHEN passenger_count > 0
            THEN passenger_count::INTEGER

        ELSE NULL

    END AS passenger_count,


    -- Preserve passenger data quality information

    CASE

        WHEN passenger_count IS NULL
            THEN 'Missing'

        WHEN passenger_count <= 0
            THEN 'Invalid'

        ELSE 'Valid'

    END AS passenger_quality,


    trip_distance,

    fare_amount,

    COALESCE(tip_amount, 0) AS tip_amount,

    total_amount,

    payment_type,


    -- Trip duration

    ROUND(

        (
            EXTRACT(
                EPOCH FROM
                tpep_dropoff_datetime
                - tpep_pickup_datetime
            ) / 60
        )::NUMERIC,

        2

    ) AS trip_duration_minutes,


    -- Tip percentage

    ROUND(

        (
            COALESCE(tip_amount, 0)
            / NULLIF(fare_amount, 0)
            * 100
        )::NUMERIC,

        2

    ) AS tip_percentage,


    -- Average trip speed

    ROUND(

        (
            trip_distance
            / NULLIF(
                EXTRACT(
                    EPOCH FROM
                    tpep_dropoff_datetime
                    - tpep_pickup_datetime
                ) / 3600,
                0
            )
        )::NUMERIC,

        2

    ) AS average_speed_mph


FROM bronze.yellow_taxi_raw


WHERE trip_distance > 0

    AND fare_amount > 0

    AND total_amount > 0

    AND tpep_pickup_datetime IS NOT NULL

    AND tpep_dropoff_datetime > tpep_pickup_datetime;


CREATE INDEX idx_silver_pickup_date

ON silver.yellow_taxi_cleaned (pickup_date);


ANALYZE silver.yellow_taxi_cleaned;
