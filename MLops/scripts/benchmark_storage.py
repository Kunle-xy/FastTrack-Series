import time

from pathlib import Path

import pandas as pd


parquet_path = Path(
    "data/raw/taxi_training_data.parquet"
)

csv_path = Path(
    "benchmarks/taxi_training_data.csv"
)

csv_path.parent.mkdir(
    parents=True,
    exist_ok=True
)


df = pd.read_parquet(parquet_path)


# Benchmark CSV writing

start = time.perf_counter()

df.to_csv(
    csv_path,
    index=False
)

csv_write_time = time.perf_counter() - start


# Benchmark Parquet writing

benchmark_parquet_path = Path(
    "benchmarks/taxi_training_data.parquet"
)

start = time.perf_counter()

df.to_parquet(
    benchmark_parquet_path,
    compression="snappy",
    index=False
)

parquet_write_time = time.perf_counter() - start


# Benchmark CSV reading

start = time.perf_counter()

pd.read_csv(
    csv_path,
    parse_dates=["pickup_datetime"]
)

csv_read_time = time.perf_counter() - start


# Benchmark Parquet reading

start = time.perf_counter()

pd.read_parquet(benchmark_parquet_path)

parquet_read_time = time.perf_counter() - start


# Compare file sizes

csv_size = csv_path.stat().st_size / 1024**2

parquet_size = (
    benchmark_parquet_path.stat().st_size / 1024**2
)


results = pd.DataFrame({

    "format": ["CSV", "Parquet"],

    "file_size_mib": [
        csv_size,
        parquet_size
    ],

    "write_time_seconds": [
        csv_write_time,
        parquet_write_time
    ],

    "read_time_seconds": [
        csv_read_time,
        parquet_read_time
    ]

})


print(results.round(4).to_string(index=False))


storage_reduction = (
    1 - parquet_size / csv_size
) * 100


print(
    f"\nStorage reduction: {storage_reduction:.2f}%"
)
