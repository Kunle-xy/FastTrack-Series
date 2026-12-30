#!/usr/bin/env bash

AIRFLOW_PROJECT_DIR="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd)"

source "$AIRFLOW_PROJECT_DIR/../.venv/bin/activate"

export AIRFLOW_HOME="$AIRFLOW_PROJECT_DIR/airflow_home"

export AIRFLOW__CORE__DAGS_FOLDER="$AIRFLOW_HOME/dags"

export AIRFLOW__CORE__LOAD_EXAMPLES=True

export AIRFLOW__CORE__EXECUTOR=LocalExecutor

export AIRFLOW__CORE__PARALLELISM=4

export AIRFLOW__API__HOST=127.0.0.1

export AIRFLOW__API__PORT=8080
