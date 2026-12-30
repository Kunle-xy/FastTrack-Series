from datetime import datetime, timezone

from airflow.sdk import dag, task


@dag(
    dag_id="scheduling_demo",

    description="Learning Airflow scheduling",

    schedule="*/5 * * * *",

    start_date=datetime(
        2026, 12, 18,
        tzinfo=timezone.utc
    ),

    catchup=False,

    max_active_runs=1,

    tags=["scheduling", "learning"]
)
def scheduling_demo():

    @task
    def extract():

        print("Extracting data")

        return {
            "total_trips": 1000,
            "total_revenue": 25000
        }

    @task
    def transform(data):

        data["average_revenue"] = (
            data["total_revenue"]
            / data["total_trips"]
        )

        return data

    @task
    def report(data):

        for key, value in data.items():

            print(f"{key}: {value}")

    raw_data = extract()

    transformed_data = transform(raw_data)

    report(transformed_data)


scheduling_demo()