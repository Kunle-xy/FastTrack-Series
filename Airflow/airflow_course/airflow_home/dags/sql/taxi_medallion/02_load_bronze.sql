CREATE TABLE IF NOT EXISTS bronze.yellow_taxi_raw AS

SELECT *

FROM public.yellow_taxi_data

WITH NO DATA;


TRUNCATE TABLE bronze.yellow_taxi_raw;


INSERT INTO bronze.yellow_taxi_raw

SELECT *

FROM public.yellow_taxi_data;


ANALYZE bronze.yellow_taxi_raw;
