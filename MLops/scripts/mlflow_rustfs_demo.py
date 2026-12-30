import mlflow


mlflow.set_experiment(
    "nyc_taxi_rustfs_demo"
)


with mlflow.start_run(

    run_name="rustfs_artifact_test"

) as run:


    mlflow.log_params({

        "model": "random_forest",

        "n_estimators": 300,

        "max_depth": 10

    })


    mlflow.log_metrics({

        "rmse": 5.92,

        "mae": 3.81,

        "r2": 0.85

    })


    mlflow.set_tags({

        "backend": "postgresql",

        "artifact_store": "rustfs",

        "environment": "development",

        "purpose": "infrastructure_test"

    })


    mlflow.log_artifact(

        "artifacts/data_quality_report.csv",

        artifact_path="data_quality"

    )


    mlflow.log_dict(

        {

            "model": "random_forest",

            "training_records": 70000,

            "validation_records": 15000,

            "test_records": 15000

        },

        "configuration/model_config.json"

    )


    mlflow.log_text(

        "PostgreSQL and RustFS integration test.",

        "reports/summary.txt"

    )


    print("Run ID:", run.info.run_id)

    print("Tracking URI:", mlflow.get_tracking_uri())

    print("Artifact URI:", mlflow.get_artifact_uri())


print("Infrastructure test completed.")
