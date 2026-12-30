SELECT
    tpep_pickup_datetime AS pickup_datetime,

    "VendorID" AS vendor_id,

    "PULocationID" AS pickup_location_id,

    "DOLocationID" AS dropoff_location_id,

    passenger_count,

    EXTRACT(
        HOUR FROM tpep_pickup_datetime
    )::INTEGER AS pickup_hour,

    EXTRACT(
        ISODOW FROM tpep_pickup_datetime
    )::INTEGER AS pickup_day_of_week,

    EXTRACT(
        MONTH FROM tpep_pickup_datetime
    )::INTEGER AS pickup_month,

    CASE
        WHEN EXTRACT(
            ISODOW FROM tpep_pickup_datetime
        ) IN (6, 7)
        THEN 1
        ELSE 0
    END AS is_weekend,

    CASE
        WHEN EXTRACT(
            ISODOW FROM tpep_pickup_datetime
        ) BETWEEN 1 AND 5

        AND (
            EXTRACT(
                HOUR FROM tpep_pickup_datetime
            ) BETWEEN 7 AND 9

            OR

            EXTRACT(
                HOUR FROM tpep_pickup_datetime
            ) BETWEEN 16 AND 18
        )

        THEN 1
        ELSE 0

    END AS is_rush_hour,

    (
        EXTRACT(
            EPOCH FROM (
                tpep_dropoff_datetime
                - tpep_pickup_datetime
            )
        ) / 60.0
    )::DOUBLE PRECISION AS trip_duration_minutes

FROM public.yellow_taxi_data

WHERE tpep_pickup_datetime IS NOT NULL

    AND tpep_dropoff_datetime > tpep_pickup_datetime

    AND tpep_pickup_datetime >= :start_date

    AND tpep_pickup_datetime < :end_date

ORDER BY tpep_pickup_datetime, "index"

LIMIT :max_records;