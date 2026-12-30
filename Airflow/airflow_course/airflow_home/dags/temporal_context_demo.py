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
    dag_id="temporal_context_demo",

    schedule=CronDataIntervalTimetable(
        "*/5 * * * *",
        timezone="UTC"
    ),

    start_date=datetime(
        2026, 12, 18,
        tzinfo=timezone.utc
    ),

    catchup=False,

    max_active_runs=1,

    tags=["scheduling", "temporal"]
)
def temporal_context_demo():

    @task
    def inspect_context():

        context = get_current_context()

        logical_date = context.get(
            "logical_date"
        )

        interval_start = context.get(
            "data_interval_start"
        )

        interval_end = context.get(
            "data_interval_end"
        )

        run_id = context["run_id"]

        actual_time = datetime.now(
            timezone.utc
        )

        print(f"Logical date: {logical_date}")

        print(f"Interval start: {interval_start}")

        print(f"Interval end: {interval_end}")

        print(f"Actual task time: {actual_time}")

        print(f"Run ID: {run_id}")

        if interval_start is not None and interval_end is not None:

            duration = (
                interval_end - interval_start
            ).total_seconds()

            print(f"Interval duration: {duration} seconds")

    inspect_context()


temporal_context_demo()