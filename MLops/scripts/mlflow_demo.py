import mlflow


# Configure local SQLite tracking

mlflow.set_tracking_uri(
    "sqlite:///mlflow_demo.db"
)


# Create or select an experiment

mlflow.set_experiment(
    "nyc_taxi_mlflow_demo"
)


# Start an experiment run

with mlflow.start_run(
    run_name="first_experiment"
) as run:

    # Log model parameters

    mlflow.log_params({

        "model": "random_forest",

        "n_estimators": 100,

        "max_depth": 6,

        "random_state": 42

    })


    # Log hypothetical evaluation metrics

    mlflow.log_metrics({

        "rmse": 6.42,

        "mae": 4.18,

        "r2": 0.81

    })


    # Log descriptive tags

    mlflow.set_tags({

        "author": "kunle",

        "environment": "development",

        "purpose": "mlflow_learning"

    })


    # Log an existing artifact

    mlflow.log_artifact(

        "artifacts/data_quality_report.csv",

        artifact_path="data_quality"

    )


    # Inspect run information

    print(
        f"Run ID: {run.info.run_id}"
    )

    print(
        f"Experiment ID: {run.info.experiment_id}"
    )

    print(
        f"Artifact URI: {run.info.artifact_uri}"
    )


print("Experiment completed successfully.")
