from datetime import datetime, timezone

from airflow.sdk import (
    dag,
    task,
    get_current_context
)

from airflow.timetables.interval import (
    CronDataIntervalTimetable
)


@dag(
    dag_id="taxi_temporal_pipeline",

    schedule=CronDataIntervalTimetable(
        "0 0 * * *",
        timezone="America/New_York"
    ),

    start_date=datetime(
        2025, 1, 1,
        tzinfo=timezone.utc
    ),

    catchup=False,

    max_active_runs=1,

    tags=["taxi", "postgres", "temporal"]
)
def taxi_temporal_pipeline():

    @task
    def extract_daily_metrics():

        from airflow.providers.postgres.hooks.postgres import (
            PostgresHook
        )

        context = get_current_context()

        interval_start = context["data_interval_start"]

        interval_end = context["data_interval_end"]

        # Convert to NYC local time, assuming the source
        # timestamps are stored without timezone information.

        start = interval_start.in_timezone(
            "America/New_York"
        ).naive()

        end = interval_end.in_timezone(
            "America/New_York"
        ).naive()

        hook = PostgresHook(
            postgres_conn_id="ny_taxi_postgres"
        )

        sql = """
            SELECT

                COUNT(*) AS total_trips,

                COALESCE(
                    SUM(total_amount), 0
                ) AS total_revenue,

                COALESCE(
                    AVG(trip_distance), 0
                ) AS average_distance

            FROM public.yellow_taxi_data

            WHERE tpep_pickup_datetime >= %s

                AND tpep_pickup_datetime < %s;
        """

        result = hook.get_first(

            sql,

            parameters=(start, end)

        )

        return {

            "interval_start": str(start),

            "interval_end": str(end),

            "total_trips": result[0],

            "total_revenue": str(result[1]),

            "average_distance": float(result[2])

        }


    @task
    def generate_report(metrics):

        print("DAILY TAXI PERFORMANCE")

        for key, value in metrics.items():

            print(f"{key}: {value}")


    metrics = extract_daily_metrics()

    generate_report(metrics)


taxi_temporal_pipeline()