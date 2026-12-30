import os

import mlflow


tracking_uri = os.environ[
    "MLFLOW_TRACKING_URI"
]

mlflow.set_tracking_uri(
    tracking_uri
)

mlflow.set_experiment(
    "nyc_taxi_postgres_demo"
)


with mlflow.start_run(
    run_name="postgres_backend_test"
) as run:

    mlflow.log_params({

        "model": "random_forest",

        "n_estimators": 200,

        "max_depth": 8

    })

    mlflow.log_metrics({

        "rmse": 6.21,

        "mae": 3.95,

        "r2": 0.83

    })

    mlflow.set_tags({

        "backend": "postgresql",

        "environment": "development",

        "purpose": "infrastructure_test"

    })

    mlflow.log_artifact(

        "artifacts/data_quality_report.csv",

        artifact_path="data_quality"

    )

    print(
        f"Tracking URI: {mlflow.get_tracking_uri()}"
    )

    print(
        f"Run ID: {run.info.run_id}"
    )

    print(
        f"Artifact URI: {mlflow.get_artifact_uri()}"
    )


print("Remote experiment completed.")
