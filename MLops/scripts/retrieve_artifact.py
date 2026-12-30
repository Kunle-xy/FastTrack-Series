import mlflow

from mlflow import MlflowClient


client = MlflowClient()


experiment = client.get_experiment_by_name(

    "nyc_taxi_rustfs_demo"

)


if experiment is None:

    raise RuntimeError(
        "Experiment does not exist."
    )


runs = client.search_runs(

    experiment_ids=[
        experiment.experiment_id
    ],

    filter_string="attributes.status = 'FINISHED'",

    order_by=["attributes.start_time DESC"],

    max_results=1

)


if not runs:

    raise RuntimeError(
        "No completed runs found."
    )


run_id = runs[0].info.run_id


local_path = mlflow.artifacts.download_artifacts(

    run_id=run_id,

    artifact_path="reports/summary.txt"

)


print("Downloaded artifact:", local_path)


with open(local_path) as file:

    print(file.read())
