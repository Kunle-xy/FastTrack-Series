import os
import json
import logging

from pathlib import Path

import boto3
import pandas as pd

from botocore.config import Config


logging.basicConfig(

    level=logging.INFO,

    format="%(asctime)s | %(levelname)s | %(message)s"

)


logger = logging.getLogger(__name__)


def get_s3_client():

    return boto3.client(

        service_name="s3",

        endpoint_url=os.environ[
            "MLFLOW_S3_ENDPOINT_URL"
        ],

        config=Config(
            s3={
                "addressing_style": "path"
            }
        )

    )


def ensure_bucket_exists(s3, bucket_name):

    existing_buckets = {

        bucket["Name"]

        for bucket in s3.list_buckets()["Buckets"]

    }


    if bucket_name not in existing_buckets:

        s3.create_bucket(
            Bucket=bucket_name
        )

        logger.info(
            "Created bucket: %s",
            bucket_name
        )

    else:

        logger.info(
            "Bucket already exists: %s",
            bucket_name
        )


def upload_report(s3, bucket_name):

    local_path = Path(
        "artifacts/data_quality_report.csv"
    )


    if not local_path.exists():

        raise FileNotFoundError(local_path)


    s3.upload_file(

        Filename=str(local_path),

        Bucket=bucket_name,

        Key="data_quality/report.csv"

    )


    logger.info("Data quality report uploaded.")


def upload_config(s3, bucket_name):

    config = {

        "model": "random_forest",

        "n_estimators": 200,

        "max_depth": 10

    }


    s3.put_object(

        Bucket=bucket_name,

        Key="configuration/model.json",

        Body=json.dumps(
            config,
            indent=4
        ).encode("utf-8"),

        ContentType="application/json"

    )


    logger.info("Model configuration uploaded.")


def list_objects(s3, bucket_name):

    paginator = s3.get_paginator(
        "list_objects_v2"
    )


    records = []


    for page in paginator.paginate(

        Bucket=bucket_name

    ):

        for obj in page.get("Contents", []):

            records.append({

                "key": obj["Key"],

                "size_bytes": obj["Size"],

                "last_modified": obj["LastModified"]

            })


    return pd.DataFrame(records)


def download_report(s3, bucket_name):

    output_dir = Path("downloads")

    output_dir.mkdir(
        exist_ok=True
    )


    output_path = output_dir / "report.csv"


    s3.download_file(

        Bucket=bucket_name,

        Key="data_quality/report.csv",

        Filename=str(output_path)

    )


    logger.info(
        "Downloaded report to %s",
        output_path
    )


    return output_path


def read_report(s3, bucket_name):

    response = s3.get_object(

        Bucket=bucket_name,

        Key="data_quality/report.csv"

    )


    body = response["Body"]


    try:

        return pd.read_csv(body)

    finally:

        body.close()


def main():

    s3 = get_s3_client()


    bucket_name = os.environ[
        "MLFLOW_ARTIFACT_BUCKET"
    ]


    ensure_bucket_exists(
        s3,
        bucket_name
    )


    upload_report(
        s3,
        bucket_name
    )


    upload_config(
        s3,
        bucket_name
    )


    objects = list_objects(
        s3,
        bucket_name
    )


    print("\nAvailable objects:")

    print(objects.to_string(index=False))


    download_report(
        s3,
        bucket_name
    )


    report = read_report(
        s3,
        bucket_name
    )


    print("\nData quality report:")

    print(report.head())


    logger.info(
        "RustFS demonstration completed."
    )


if __name__ == "__main__":

    main()