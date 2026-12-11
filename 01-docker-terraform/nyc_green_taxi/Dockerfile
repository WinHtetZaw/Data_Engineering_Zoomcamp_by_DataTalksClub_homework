
FROM python:3.13.11-slim

COPY --from=ghcr.io/astral-sh/uv:latest /uv /bin/

WORKDIR /code

ENV PATH="/code/.venv/bin:$PATH"

COPY pyproject.toml .python-version uv.lock ./
RUN uv sync --locked

COPY ingest_trip_data.py ingest_zone_data.py green_tripdata_2025-11.parquet ./

ENTRYPOINT ["uv", "run", "python"]
