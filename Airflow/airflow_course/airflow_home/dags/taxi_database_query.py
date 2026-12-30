from airflow.sdk import dag, task

from datetime import datetime, timezone


@dag(
    dag_id="taxi_database_query",
    schedule=None,
    start_date=datetime(2026, 12, 17, tzinfo=timezone.utc),
    catchup=False
)
def taxi_database_query():

    @task
    def query_database():

        from airflow.providers.postgres.hooks.postgres import (
            PostgresHook
        )

        hook = PostgresHook(
            postgres_conn_id="ny_taxi_postgres"
        )

        sql = """
            SELECT

                COUNT(*) AS total_trips,

                SUM(passenger_count) AS total_passengers,

                ROUND(
                    SUM(total_amount)::NUMERIC, 2
                ) AS total_revenue,

                ROUND(
                    AVG(trip_distance)::NUMERIC, 2
                ) AS average_distance

            FROM public.yellow_taxi_data;
        """

        result = hook.get_first(sql)

        metrics = {

            "total_trips": result[0],

            "total_passengers": result[1],

            "total_revenue": (
                float(result[2])
                if result[2] is not None else None
            ),

            "average_distance": (
                float(result[3])
                if result[3] is not None else None
            )
        }

        return metrics

    @task
    def generate_report(metrics):

        print("NYC TAXI PERFORMANCE REPORT")

        for key, value in metrics.items():

            print(f"{key}: {value}")

    metrics = query_database()

    generate_report(metrics)


taxi_database_query()
