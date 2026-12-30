from datetime import datetime, timezone, timedelta

from pathlib import Path

from airflow.sdk import dag, task, task_group

from airflow.providers.common.sql.operators.sql import (
    SQLExecuteQueryOperator
)

from airflow.exceptions import AirflowFailException


DAG_DIRECTORY = Path(__file__).resolve().parent

SQL_DIRECTORY = DAG_DIRECTORY / "sql" / "taxi_medallion"

CONNECTION_ID = "ny_taxi_postgres"


@dag(
    dag_id="taxi_medallion_pipeline",

    description="NYC taxi Medallion data pipeline",

    schedule=None,

    start_date=datetime(
        2026, 12, 17,
        tzinfo=timezone.utc
    ),

    catchup=False,

    max_active_runs=1,

    template_searchpath=[str(SQL_DIRECTORY)],

    default_args={

        "owner": "kunle",

        "retries": 2,

        "retry_delay": timedelta(seconds=30),

        "execution_timeout": timedelta(minutes=30)

    },

    tags=[
        "nyc_taxi",
        "postgres",
        "medallion",
        "etl"
    ]
)
def taxi_medallion_pipeline():

    create_schemas = SQLExecuteQueryOperator(

        task_id="create_schemas",

        conn_id=CONNECTION_ID,

        sql="01_create_schemas.sql",

        autocommit=False,

        split_statements=True,

        do_xcom_push=False

    )


    @task_group(group_id="bronze")
    def bronze_layer():

        SQLExecuteQueryOperator(

            task_id="load_raw_data",

            conn_id=CONNECTION_ID,

            sql="02_load_bronze.sql",

            autocommit=False,

            split_statements=True,

            do_xcom_push=False

        )


    @task_group(group_id="silver")
    def silver_layer():

        SQLExecuteQueryOperator(

            task_id="clean_and_transform",

            conn_id=CONNECTION_ID,

            sql="03_load_silver.sql",

            autocommit=False,

            split_statements=True,

            do_xcom_push=False

        )


    @task_group(group_id="gold")
    def gold_layer():

        SQLExecuteQueryOperator(

            task_id="aggregate_daily_metrics",

            conn_id=CONNECTION_ID,

            sql="04_load_gold.sql",

            autocommit=False,

            split_statements=True,

            do_xcom_push=False

        )


    @task(retries=0)
    def validate_data():

        from airflow.providers.postgres.hooks.postgres import (
            PostgresHook
        )

        from decimal import Decimal

        hook = PostgresHook(
            postgres_conn_id=CONNECTION_ID
        )

        sql = (
            SQL_DIRECTORY / "05_quality_checks.sql"
        ).read_text()

        result = hook.get_first(sql)

        bronze_count = result[0]

        silver_count = result[1]

        gold_count = result[2]

        silver_revenue = Decimal(str(result[3]))

        gold_revenue = Decimal(str(result[4]))

        if bronze_count == 0:

            raise AirflowFailException(
                "Bronze table is empty"
            )

        if silver_count > bronze_count:

            raise AirflowFailException(
                "Silver count exceeds Bronze count"
            )

        if silver_count != gold_count:

            raise AirflowFailException(
                "Silver and Gold counts do not match"
            )

        acceptance_rate = (
            silver_count / bronze_count * 100
        )

        if acceptance_rate < 90:

            raise AirflowFailException(
                f"Low acceptance rate: {acceptance_rate:.2f}%"
            )

        revenue_difference = abs(
            silver_revenue - gold_revenue
        )

        number_of_days = hook.get_first(
            """
            SELECT COUNT(*)
            FROM gold.taxi_daily_metrics;
            """
        )[0]

        tolerance = (
            Decimal("0.005") * number_of_days
            + Decimal("0.01")
        )

        if revenue_difference > tolerance:

            raise AirflowFailException(
                f"Revenue mismatch: {revenue_difference}"
            )

        return {

            "bronze_count": bronze_count,

            "silver_count": silver_count,

            "gold_count": gold_count,

            "rejected_records":
                bronze_count - silver_count,

            "acceptance_rate":
                round(acceptance_rate, 2),

            "total_revenue":
                str(gold_revenue),

            "status": "PASSED"

        }


    @task
    def generate_report(metrics):

        print("=" * 50)

        print("NYC TAXI DATA PIPELINE REPORT")

        print("=" * 50)

        for key, value in metrics.items():

            print(f"{key}: {value}")

        print("=" * 50)


    bronze = bronze_layer()

    silver = silver_layer()

    gold = gold_layer()

    validation = validate_data()

    report = generate_report(validation)

    create_schemas >> bronze >> silver >> gold

    gold >> validation >> report


taxi_medallion_pipeline()
