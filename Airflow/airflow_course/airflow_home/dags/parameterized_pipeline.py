from airflow.sdk import dag, task, Param, get_current_context

from datetime import datetime, timezone


@dag(
    dag_id="parameterized_pipeline",
    schedule=None,
    start_date=datetime(2026, 12, 17, tzinfo=timezone.utc),
    catchup=False,

    params={

        "year": Param(
            default=2025,
            type="integer",
            minimum=2009,
            maximum=2026
        ),

        "month": Param(
            default=1,
            type="integer",
            minimum=1,
            maximum=12
        ),

        "taxi_type": Param(
            default="yellow",
            type="string",
            enum=["yellow", "green"]
        )
    }
)
def parameterized_pipeline():

    @task
    def generate_url():

        context = get_current_context()

        params = context["params"]

        year = params["year"]

        month = params["month"]

        taxi_type = params["taxi_type"]

        filename = (
            f"{taxi_type}_tripdata_"
            f"{year}-{month:02d}.parquet"
        )

        url = (
            "https://d37ci6vzurychx.cloudfront.net/"
            f"trip-data/{filename}"
        )

        print(url)

        return url

    @task
    def download_data(url):

        print(f"Downloading from: {url}")

    download_data(generate_url())


parameterized_pipeline()
