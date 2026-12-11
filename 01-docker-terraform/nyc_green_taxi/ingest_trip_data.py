from pathlib import Path

import click
import pyarrow.parquet as pq
from sqlalchemy import create_engine
from tqdm.auto import tqdm


DEFAULT_INPUT_FILE = Path(__file__).with_name("green_tripdata_2025-11.parquet")
BATCH_SIZE = 100_000


@click.command()
@click.option("--pg-user", default="root")
@click.option("--pg-pass", default="root")
@click.option("--pg-host", default="localhost")
@click.option("--pg-port", default=5432, type=int)
@click.option("--pg-db", default="ny_taxi")
@click.option("--target-table", default="green_taxi_data")
@click.option(
    "--input-file",
    type=click.Path(exists=True, dir_okay=False, path_type=Path),
    default=DEFAULT_INPUT_FILE,
    show_default=True,
)
def run(pg_user, pg_pass, pg_host, pg_port, pg_db, target_table, input_file):
    parquet_file = pq.ParquetFile(input_file)
    engine = create_engine(
        f"postgresql+psycopg://{pg_user}:{pg_pass}"
        f"@{pg_host}:{pg_port}/{pg_db}"
    )

    total_rows = 0
    try:
        empty_df = parquet_file.schema_arrow.empty_table().to_pandas()
        empty_df.to_sql(
            name=target_table,
            con=engine,
            if_exists="replace",
            index=False,
        )
        print(f"Created table {target_table}")

        batches = parquet_file.iter_batches(batch_size=BATCH_SIZE)
        for batch in tqdm(batches, desc="Ingesting trip data"):
            df_chunk = batch.to_pandas()
            df_chunk.to_sql(
                name=target_table,
                con=engine,
                if_exists="append",
                index=False,
            )
            total_rows += len(df_chunk)
            print("Inserted:", len(df_chunk))

        print("Total rows inserted:", total_rows)
    finally:
        engine.dispose()


if __name__ == "__main__":
    run()
