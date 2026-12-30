from airflow.sdk import dag, task, get_current_context

from datetime import datetime, timezone, timedelta


@dag(
    dag_id="retry_pipeline",
    schedule=None,
    start_date=datetime(2026, 12, 17, tzinfo=timezone.utc),
    catchup=False,

    default_args={
        "retries": 3,
        "retry_delay": timedelta(seconds=10)
    }
)
def retry_pipeline():

    @task
    def extract():

        context = get_current_context()

        attempt = context["ti"].try_number

        print(f"Current attempt: {attempt}")

        if attempt < 3:

            raise ConnectionError(
                "Simulated temporary network failure"
            )

        print("Connection successful")

        return "Data extracted"

    @task
    def transform(data):

        print(data)

        print("Transformation completed")

    transform(extract())


retry_pipeline()
