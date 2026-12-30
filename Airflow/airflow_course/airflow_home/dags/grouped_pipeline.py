from airflow.sdk import dag, task, task_group

from datetime import datetime, timezone


@dag(
    dag_id="grouped_pipeline",
    schedule=None,
    start_date=datetime(2026, 12, 17, tzinfo=timezone.utc),
    catchup=False
)
def grouped_pipeline():

    @task_group(group_id="ingestion")
    def ingestion():

        @task
        def download_data():
            print("Downloading taxi data")

        @task
        def validate_file():
            print("Validating file")

        download_data() >> validate_file()

    @task_group(group_id="transformation")
    def transformation():

        @task
        def clean_data():
            print("Cleaning data")

        @task
        def calculate_revenue():
            print("Calculating revenue")

        @task
        def calculate_passengers():
            print("Calculating passengers")

        cleaned = clean_data()

        cleaned >> [
            calculate_revenue(),
            calculate_passengers()
        ]

    @task_group(group_id="reporting")
    def reporting():

        @task
        def generate_report():
            print("Generating report")

        @task
        def publish_report():
            print("Publishing report")

        generate_report() >> publish_report()

    A = ingestion()

    B = transformation()

    C = reporting()

    A >> B >> C


grouped_pipeline()
