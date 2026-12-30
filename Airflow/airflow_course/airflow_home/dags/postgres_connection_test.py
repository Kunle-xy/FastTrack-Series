from airflow.sdk import dag, task

from datetime import datetime, timezone


@dag(
    dag_id="postgres_connection_test",
    schedule=None,
    start_date=datetime(2026, 12, 17, tzinfo=timezone.utc),
    catchup=False,
    tags=["postgres", "learning"]
)
def postgres_connection_test():

    @task
    def test_connection():

        from airflow.providers.postgres.hooks.postgres import (
            PostgresHook
        )

        hook = PostgresHook(
            postgres_conn_id="ny_taxi_postgres"
        )

        result = hook.get_first(
            "SELECT current_database(), current_user;"
        )

        print(f"Database: {result[0]}")

        print(f"User: {result[1]}")

    test_connection()


postgres_connection_test()
