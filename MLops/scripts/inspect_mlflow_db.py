import sqlite3

import pandas as pd


with sqlite3.connect(
    "mlflow_demo.db"
) as connection:

    tables = pd.read_sql_query(

        """
        SELECT name

        FROM sqlite_master

        WHERE type = 'table'

        ORDER BY name;
        """,

        connection

    )

    print("\nMLflow database tables:")

    print(tables.to_string(index=False))


    experiments = pd.read_sql_query(

        "SELECT * FROM experiments;",

        connection

    )

    print("\nExperiments:")

    print(experiments)


    runs = pd.read_sql_query(

        """
        SELECT
            run_uuid,
            experiment_id,
            status

        FROM runs;
        """,

        connection

    )

    print("\nRuns:")

    print(runs)


    metrics = pd.read_sql_query(

        "SELECT * FROM metrics;",

        connection

    )

    print("\nMetrics:")

    print(metrics)
