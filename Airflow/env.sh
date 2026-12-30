#!/usr/bin/env bash

export AIRFLOW_HOME="$HOME/data_engineering/airflow_course/airflow_home"

export AIRFLOW__CORE__DAGS_FOLDER="$AIRFLOW_HOME/dags"

export AIRFLOW__CORE__LOAD_EXAMPLES=False

export AIRFLOW__CORE__EXECUTOR=LocalExecutor

export AIRFLOW__CORE__PARALLELISM=4

export AIRFLOW__API__HOST=127.0.0.1

export AIRFLOW__API__PORT=8080
