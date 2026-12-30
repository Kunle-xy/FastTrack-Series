import logging

import pandas as pd


logger = logging.getLogger(__name__)


def chronological_split(
    df: pd.DataFrame,
    train_ratio: float = 0.70,
    validation_ratio: float = 0.15,
    test_ratio: float = 0.15
) -> dict[str, pd.DataFrame]:

    ratios = [
        train_ratio,
        validation_ratio,
        test_ratio
    ]

    if any(ratio <= 0 for ratio in ratios):

        raise ValueError(
            "All split ratios must be positive"
        )

    if abs(sum(ratios) - 1.0) > 1e-8:

        raise ValueError(
            "Split ratios must sum to 1"
        )

    if len(df) < 3:

        raise ValueError(
            "Insufficient records for splitting"
        )

    df = df.sort_values(
        "pickup_datetime",
        kind="stable"
    ).reset_index(drop=True)

    n = len(df)

    train_end = int(
        n * train_ratio
    )

    validation_end = int(

        n * (
            train_ratio + validation_ratio
        )

    )

    train_cutoff = df.iloc[
        train_end
    ]["pickup_datetime"]

    validation_cutoff = df.iloc[
        validation_end
    ]["pickup_datetime"]

    train_df = df.loc[

        df["pickup_datetime"] < train_cutoff

    ].copy()

    validation_df = df.loc[

        (df["pickup_datetime"] >= train_cutoff)

        &

        (df["pickup_datetime"] < validation_cutoff)

    ].copy()

    test_df = df.loc[

        df["pickup_datetime"] >= validation_cutoff

    ].copy()

    datasets = {

        "train": train_df,

        "validation": validation_df,

        "test": test_df

    }

    for name, dataset in datasets.items():

        if dataset.empty:

            raise ValueError(
                f"{name} dataset is empty"
            )

        logger.info(

            "%s: %s records | %s to %s",

            name,

            len(dataset),

            dataset["pickup_datetime"].min(),

            dataset["pickup_datetime"].max()

        )

    return datasets
