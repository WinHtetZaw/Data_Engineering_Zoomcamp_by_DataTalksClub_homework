# Local setup

## 1. Create the Python environment

```bash
uv init --python=3.13
uv add click pandas psycopg[binary,pool] pyarrow sqlalchemy tqdm
uv add --dev jupyter pgcli
```

## 2. Start PostgreSQL and pgAdmin

```bash
docker compose up
```

Open pgAdmin at `http://localhost:5051`.

### Register the PostgreSQL server

1. Right-click **Servers** and select **Register → Server**.
2. Enter a server name, for example `NY Taxi`, in the **General** tab.
3. In the **Connection** tab, use:

| Field | Value |
| --- | --- |
| Host name/address | `pgdatabase` |
| Port | `5432` |
| Maintenance database | `ny_taxi` |
| Username | `root` |
| Password | `root` |

## 3. Build the ingestion image

```bash
docker build -t taxi_ingest:v01 .
```

## 4. Ingest the Green Taxi parquet file

By default, the script reads `green_tripdata_2025-11.parquet` from the project directory and loads it into `green_taxi_data` in batches of 100,000 rows.

Optional overrides:

```bash
docker run -it --rm \
  --network=nyc_green_taxi_default \
  taxi_ingest:v01 \
  ingest_trip_data.py \
  --pg-user=root \
  --pg-pass=root \
  --pg-host=pgdatabase \
  --pg-port=5432 \
  --pg-db=ny_taxi \
  --target-table=green_taxi_trips
```

## 5. Ingest the Green Taxi zone CSV file

By default, the script uses:

- Host: `localhost`
- Port: `5432`
- Database: `ny_taxi`
- Username: `root`
- Password: `root`
- Target table: `green_taxi_data`

For the homework zone lookups, load the CSV into `green_taxi_zones`:

```bash
docker run -it --rm \
  --network=nyc_green_taxi_default \
  taxi_ingest:v01 \
  ingest_zone_data.py \
  --pg-user=root \
  --pg-pass=root \
  --pg-host=pgdatabase \
  --pg-port=5432 \
  --pg-db=ny_taxi \
  --target-table=zones
```