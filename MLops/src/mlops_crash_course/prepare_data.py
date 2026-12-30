import logging

from pathlib import Path

import pandas as pd

from mlops_crash_course.ingestion import load_config

from mlops_crash_course.validation import (

    profile_data,

    validate_data,

    validate_consistency

)

from mlops_crash_course.splitting import (
    chronological_split
)


logging.basicConfig(

    level=logging.INFO,

    format="%(asctime)s | %(levelname)s | %(message)s"

)


logger = logging.getLogger(__name__)


def save_datasets(
    datasets: dict[str, pd.DataFrame]
) -> None:

    output_dir = Path(
        "data/processed"
    )

    output_dir.mkdir(
        parents=True,
        exist_ok=True
    )

    for name, dataset in datasets.items():

        output_path = (
            output_dir / f"{name}.parquet"
        )

        dataset.to_parquet(

            output_path,

            engine="pyarrow",

            compression="snappy",

            index=False

        )

        logger.info(

            "Saved %s records to %s",

            len(dataset),

            output_path

        )


def main():

    config = load_config()

    input_path = config[
        "storage"
    ]["output_path"]

    df = pd.read_parquet(
        input_path
    )

    logger.info(
        "Loaded %s records",
        len(df)
    )

    quality_report = profile_data(df)

    print(quality_report)

    df = validate_data(df)

    validate_consistency(df)

    datasets = chronological_split(

        df,

        **config["split"]

    )

    save_datasets(datasets)

    logger.info(
        "Data preparation completed successfully"
    )


if __name__ == "__main__":

    main()