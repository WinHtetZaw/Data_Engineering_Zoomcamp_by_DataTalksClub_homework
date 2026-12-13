# Data Engineering Zoomcamp — Docker & Terraform Homework

A concise record of commands, SQL queries, and answers for the Docker, SQL, and Terraform homework.

## Table of Contents

- [Question 1. Understanding Docker images](#question-1-understanding-docker-images)
- [Question 2. Understanding Docker networking and docker-compose](#question-2-understanding-docker-networking-and-docker-compose)
- [Question 3. Counting short trips](#question-3-counting-short-trips)
- [Question 4. Longest trip for each day](#question-4-longest-trip-for-each-day)
- [Question 5. Biggest pickup zone](#question-5-biggest-pickup-zone)
- [Question 6. Largest tip](#question-6-largest-tip)
- [Question 7. Terraform Workflow](#question-7-terraform-workflow)
- [Local setup](#local-setup)

---

## Question 1. Understanding Docker images

Run docker with the `python:3.13` image. Use an entrypoint `bash` to interact with the container.

What's the version of `pip` in the image?

**Given:**

- 25.3
- 24.3.1
- 24.2.1
- 23.3.1

> Note: if you run this after the cohort, the actual version may differ from the options above. Just use the value you get. The options reflect the versions available during the live cohort.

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

## Question 2. Understanding Docker networking and docker-compose

Given the following `docker-compose.yaml`, what is the `hostname` and `port` that pgadmin should use to connect to the postgres database?

**Given:**

```yaml
services:
  db:
    container_name: postgres
    image: postgres:17-alpine
    environment:
      POSTGRES_USER: 'postgres'
      POSTGRES_PASSWORD: 'postgres'
      POSTGRES_DB: 'ny_taxi'
    ports:
      - '5433:5432'
    volumes:
      - vol-pgdata:/var/lib/postgresql/data

  pgadmin:
    container_name: pgadmin
    image: dpage/pgadmin4:latest
    environment:
      PGADMIN_DEFAULT_EMAIL: "pgadmin@pgadmin.com"
      PGADMIN_DEFAULT_PASSWORD: "pgadmin"
    ports:
      - "8080:80"
    volumes:
      - vol-pgadmin_data:/var/lib/pgadmin

volumes:
  vol-pgdata:
    name: vol-pgdata
  vol-pgadmin_data:
    name: vol-pgadmin_data
```

- postgres:5433
- localhost:5432
- db:5433
- postgres:5432
- db:5432

If multiple answers are correct, select any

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

## Question 3. Counting short trips

For the trips in November 2025 (lpep_pickup_datetime between '2025-11-01' and '2025-12-01', exclusive of the upper bound), how many trips had a `trip_distance` of less than or equal to 1 mile?

**Given:**

- 7,853
- 8,007
- 8,254
- 8,421

```sql
SELECT COUNT(*) AS trips
FROM green_taxi_trips
WHERE lpep_pickup_datetime >= '2025-11-01'
  AND lpep_pickup_datetime < '2025-12-01'
  AND trip_distance <= 1;
```

**Answer:** `8,007` trips

---

## Question 4. Longest trip for each day

Which was the pick up day with the longest trip distance? Only consider trips with `trip_distance` less than 100 miles (to exclude data errors).

Use the pick up time for your calculations.

**Given:**

- 2025-11-14
- 2025-11-20
- 2025-11-23
- 2025-11-25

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

## Question 5. Biggest pickup zone

Which was the pickup zone with the largest `total_amount` (sum of all trips) on November 18th, 2025?

**Given:**

- East Harlem North
- East Harlem South
- Morningside Heights
- Forest Hills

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

## Question 6. Largest tip

For the passengers picked up in the zone named "East Harlem North" in November 2025, which was the drop off zone that had the largest tip?

Note: it's `tip` , not `trip`. We need the name of the zone, not the ID.

**Given:**

- JFK Airport
- Yorkville West
- East Harlem North
- LaGuardia Airport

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

## Question 7. Terraform Workflow

Which of the following sequences, respectively, describes the workflow for:
1. Downloading the provider plugins and setting up backend,
2. Generating proposed changes and auto-executing the plan
3. Remove all resources managed by terraform`

**Given:**

- terraform import, terraform apply -y, terraform destroy
- teraform init, terraform plan -auto-apply, terraform rm
- terraform init, terraform run -auto-approve, terraform destroy
- terraform init, terraform apply -auto-approve, terraform destroy
- terraform import, terraform apply -y, terraform rm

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
