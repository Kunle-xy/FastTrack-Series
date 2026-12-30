import pandas as pd
import pandera.pandas as pa


df = pd.DataFrame({

    "pickup_hour": [8, 12, 27, 18],

    "trip_duration": [24.5, 15.2, -5.2, 35.6]

})


schema = pa.DataFrameSchema({

    "pickup_hour": pa.Column(

        int,

        checks=pa.Check.in_range(0, 23),

        nullable=False

    ),

    "trip_duration": pa.Column(

        float,

        checks=pa.Check.gt(0),

        nullable=False

    )

})


validated_df = schema.validate(
    df,
    lazy=True
)
