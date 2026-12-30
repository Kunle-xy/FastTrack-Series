import logging
import time

from pathlib import Path

import pandas as pd
import yaml

from sqlalchemy import create_engine, text
from sqlalchemy.engine import URL

from mlops_crash_course.settings import settings


logging.basicConfig(
    level=settings.log_level,
    format="| %(asctime)s || %(levelname)s || %(message)s |"
)

logger = logging.getLogger(__name__)


def get_engine():

    database_url = URL.create(

        drivername="postgresql+psycopg2",

        username=settings.db_user,

        password=settings.db_password.get_secret_value(),

        host=settings.db_host,

        port=settings.db_port,

        database=settings.db_name

    )

    return create_engine(
        database_url,
        pool_pre_ping=True
    )


def load_config(
    config_path: str = "configs/data.yaml"
):

    with open(config_path, "r") as file:

        return yaml.safe_load(file)


def load_sql(
    sql_path: str = "sql/extract_training_data.sql"
):

    return Path(sql_path).read_text(
        encoding="utf-8"
    )


def extract_data(config: dict) -> pd.DataFrame:

    engine = get_engine()

    query = load_sql()

    params = {

        "start_date": config["extraction"]["start_date"],

        "end_date": config["extraction"]["end_date"],

        "max_records": config["extraction"]["max_records"]

    }

    logger.info("Starting data extraction")

    start_time = time.perf_counter()

    try:

        with engine.connect() as connection:

            df = pd.read_sql_query(

                sql=text(query),

                con=connection,

                params=params

            )

    finally:

        engine.dispose()

    elapsed_time = time.perf_counter() - start_time

    logger.info(
        "Extracted %s records in %.2f seconds",
        len(df),
        elapsed_time
    )

    if df.empty:

        raise ValueError(
            "No records extracted. Check the date range."
        )

    return df


def save_parquet(
    df: pd.DataFrame,
    config: dict
) -> Path:

    output_path = Path(
        config["storage"]["output_path"]
    )

    output_path.parent.mkdir(
        parents=True,
        exist_ok=True
    )

    start_time = time.perf_counter()

    df.to_parquet(

        output_path,

        engine="pyarrow",

        compression=config["storage"]["compression"],

        index=False

    )

    elapsed_time = time.perf_counter() - start_time

    file_size_mb = (
        output_path.stat().st_size / 1024**2
    )

    logger.info(
        "Dataset saved to %s",
        output_path
    )

    logger.info(
        "File size: %.2f MiB",
        file_size_mb
    )

    logger.info(
        "Storage time: %.4f seconds",
        elapsed_time
    )

    return output_path


def main():

    config = load_config()

    df = extract_data(config)

    save_parquet(df, config)

    print(df.head())

    print(df.dtypes)

    print(f"Dataset shape: {df.shape}")


if __name__ == "__main__":

    main()