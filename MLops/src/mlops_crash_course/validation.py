import logging

from pathlib import Path

import numpy as np
import pandas as pd
import pandera.pandas as pa


logger = logging.getLogger(__name__)


TAXI_SCHEMA = pa.DataFrameSchema({

    "pickup_datetime": pa.Column(

        pa.DateTime,

        nullable=False

    ),

    "vendor_id": pa.Column(

        float,

        checks=[
            pa.Check.gt(0),
            pa.Check(lambda s: s % 1 == 0)
        ],

        nullable=True

    ),

    "pickup_location_id": pa.Column(

        float,

        checks=[
            pa.Check.in_range(1, 265),
            pa.Check(lambda s: s % 1 == 0)
        ],

        nullable=False

    ),

    "dropoff_location_id": pa.Column(

        float,

        checks=[
            pa.Check.in_range(1, 265),
            pa.Check(lambda s: s % 1 == 0)
        ],

        nullable=False

    ),

    "passenger_count": pa.Column(

        float,

        checks=[
            pa.Check.ge(0),
            pa.Check(lambda s: s % 1 == 0)
        ],

        nullable=True

    ),

    "pickup_hour": pa.Column(

        int,

        checks=pa.Check.in_range(0, 23),

        nullable=False

    ),

    "pickup_day_of_week": pa.Column(

        int,

        checks=pa.Check.in_range(1, 7),

        nullable=False

    ),

    "pickup_month": pa.Column(

        int,

        checks=pa.Check.in_range(1, 12),

        nullable=False

    ),

    "is_weekend": pa.Column(

        int,

        checks=pa.Check.isin([0, 1]),

        nullable=False

    ),

    "is_rush_hour": pa.Column(

        int,

        checks=pa.Check.isin([0, 1]),

        nullable=False

    ),

    "trip_duration_minutes": pa.Column(

        float,

        checks=[
            pa.Check.gt(0),
            pa.Check(lambda s: np.isfinite(s))
        ],

        nullable=False

    )

},

    strict=True,

    coerce=True

)


def validate_data(
    df: pd.DataFrame
) -> pd.DataFrame:

    try:

        validated_df = TAXI_SCHEMA.validate(
            df,
            lazy=True
        )

        logger.info(
            "Schema validation passed for %s records",
            len(validated_df)
        )

        return validated_df

    except pa.errors.SchemaErrors as error:

        report_path = Path(
            "artifacts/validation_errors.csv"
        )

        report_path.parent.mkdir(
            parents=True,
            exist_ok=True
        )

        error.failure_cases.to_csv(
            report_path,
            index=False
        )

        logger.error(
            "Validation failed. Report saved to %s",
            report_path
        )

        raise

def validate_consistency(
    df: pd.DataFrame
) -> None:

    pickup = df["pickup_datetime"].dt

    expected_weekend = (
        pickup.dayofweek >= 5
    ).astype(int)

    expected_rush_hour = (

        (pickup.dayofweek < 5)

        &

        (
            pickup.hour.between(7, 9)

            |

            pickup.hour.between(16, 18)
        )

    ).astype(int)

    checks = {

        "pickup_hour":
            df["pickup_hour"] == pickup.hour,

        "pickup_day_of_week":
            df["pickup_day_of_week"]
            == pickup.dayofweek + 1,

        "pickup_month":
            df["pickup_month"] == pickup.month,

        "is_weekend":
            df["is_weekend"] == expected_weekend,

        "is_rush_hour":
            df["is_rush_hour"] == expected_rush_hour

    }

    for column, condition in checks.items():

        invalid_count = int(
            (~condition).sum()
        )

        if invalid_count > 0:

            raise ValueError(

                f"{column}: "
                f"{invalid_count} inconsistent records"

            )

    logger.info(
        "Cross column validation passed"
    )

def profile_data(
    df: pd.DataFrame
) -> pd.DataFrame:

    report = pd.DataFrame({

        "data_type": df.dtypes.astype(str),

        "missing_count": df.isna().sum(),

        "missing_percentage":
            df.isna().mean() * 100,

        "unique_values": df.nunique()

    })

    report_path = Path(
        "artifacts/data_quality_report.csv"
    )

    report_path.parent.mkdir(
        parents=True,
        exist_ok=True
    )

    report.to_csv(report_path)

    logger.info(
        "Total records: %s",
        len(df)
    )

    logger.info(
        "Identical extracted rows: %s",
        df.duplicated().sum()
    )

    logger.info(
        "Trips above 120 minutes: %s",
        (df["trip_duration_minutes"] > 120).sum()
    )

    return report