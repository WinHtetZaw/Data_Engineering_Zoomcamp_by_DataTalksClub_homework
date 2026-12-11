# Data Engineering Zoomcamp — Docker & Terraform Homework

A concise record of commands, SQL queries, and answers for the Docker, SQL, and Terraform homework.

## Table of Contents

- [Question 1 — Docker image and pip](#question-1--docker-image-and-pip)
- [Question 2 — Docker networking](#question-2--docker-networking)
- [Question 3 — Short trips](#question-3--short-trips)
- [Question 4 — Longest trip](#question-4--longest-trip)
- [Question 5 — Biggest pickup zone](#question-5--biggest-pickup-zone)
- [Question 6 — Largest tip](#question-6--largest-tip)
- [Question 7 — Terraform workflow](#question-7--terraform-workflow)
- [Local setup](#local-setup)

---

## Question 1 — Docker image and pip

**Prompt:** Run the `python:3.13` image with Bash as the entrypoint and check the installed pip version.

```powershell
docker run -it --rm --entrypoint=bash python:3.13
```

Inside the container:

```bash
pip --version
exit
```

**Result:** `26.2.2`

> The pip version is image-version dependent. Rebuilding or pulling a newer copy of `python:3.13` may return a different result than an older cached image.

---

## Question 2 — Docker networking

**Prompt:** Given the PostgreSQL and pgAdmin services in a Docker Compose file, which hostname and port should pgAdmin use to connect to PostgreSQL?

When connecting from pgAdmin to PostgreSQL on the Compose network, use the PostgreSQL **service/container hostname** and the **container port**, not the host-mapped port.

| Meaning | Value |
| --- | --- |
| Hostname | `postgres` or `db` |
| Container port | `5432` |
| Host port | `5433` |

The host port mapping is `5433:5432`:

- `5433` is exposed on the host.
- `5432` is the port inside the PostgreSQL container.
- `db` is the Compose service name.
- `postgres` is the container name.

**Answer:** `postgres:5432` or `db:5432`

---

## Question 3 — Short trips

**Prompt:** Count trips in November 2025 with `trip_distance <= 1` mile.

```sql
SELECT COUNT(*) AS trips
FROM green_taxi_trips
WHERE lpep_pickup_datetime >= '2025-11-01'
  AND lpep_pickup_datetime < '2025-12-01'
  AND trip_distance <= 1;
```

**Answer:** `8,007` trips

---

## Question 4 — Longest trip

**Prompt:** Find the pickup date with the longest trip distance, excluding distances greater than or equal to 100 miles.

```sql
SELECT
    CAST(lpep_pickup_datetime AS DATE) AS pickup_date,
    trip_distance
FROM green_taxi_trips
WHERE trip_distance < 100
ORDER BY trip_distance DESC
LIMIT 1;
```

**Answer:** `2025-11-14`

---

## Question 5 — Biggest pickup zone

**Prompt:** Which pickup zone had the largest sum of `total_amount` on November 18, 2025?

```sql
SELECT
    z."Zone",
    CAST(SUM(t.total_amount) AS DECIMAL(10, 2)) AS total_amount
FROM green_taxi_trips t
LEFT JOIN green_taxi_zones z
    ON t."PULocationID" = z."LocationID"
WHERE CAST(t.lpep_pickup_datetime AS DATE) = '2025-11-18'
GROUP BY z."Zone"
ORDER BY total_amount DESC
LIMIT 1;
```

**Answer:** `East Harlem North`

---

## Question 6 — Largest tip

**Prompt:** For trips picked up in East Harlem North during November 2025, which drop-off zone received the largest tip?

```sql
SELECT
    dropoff_zone."Zone" AS dropoff_zone,
    trip.tip_amount
FROM green_taxi_trips trip
INNER JOIN green_taxi_zones pickup_zone
    ON trip."PULocationID" = pickup_zone."LocationID"
INNER JOIN green_taxi_zones dropoff_zone
    ON trip."DOLocationID" = dropoff_zone."LocationID"
WHERE trip.lpep_pickup_datetime >= '2025-11-01'
  AND trip.lpep_pickup_datetime < '2025-12-01'
  AND pickup_zone."Zone" = 'East Harlem North'
ORDER BY trip.tip_amount DESC
LIMIT 1;
```

**Answer:** `Yorkville West`

---

## Question 7 — Terraform workflow

**Prompt:** Select the commands that correspond to initialization/provider setup, proposed-change application, and resource removal.

| Task | Terraform command |
| --- | --- |
| Initialize the working directory and download providers | `terraform init` |
| Generate and automatically approve the plan | `terraform apply -auto-approve` |
| Remove all managed resources | `terraform destroy` |

**Answer:**

```bash
terraform init
terraform apply -auto-approve
terraform destroy
```

---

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
