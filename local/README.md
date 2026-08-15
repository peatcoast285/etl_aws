# Local development

Start the local services after the Airflow database is initialized:

```sh
docker compose -f local/compose.yaml up airflow-init
docker compose -f local/compose.yaml up --build
```

Generate the public Olist-based fixtures before starting the retail DAG:

```sh
python scripts/prepare_source_data.py
```

Run `retail_iceberg_etl` in Airflow to upload `data/source_a/*.csv` to
`s3://airflow-lab/source_a/<dataset>/ingest_date=.../` and launch the
LocalStack Pro Glue job. It creates Parquet-backed Iceberg tables in the Glue
catalog: `silver.customers`, `silver.products`, `silver.orders`,
`gold.daily_sales`, and `gold.customer_summary`. Iceberg manages each table's
`data/` and `metadata/` objects below `s3://airflow-lab/iceberg/warehouse/`.

After it succeeds, run `trino_daily_sales` to create
`iceberg.gold.trino_daily_sales` through Trino. Query Trino from the host:

```sh
docker compose -f local/compose.yaml exec trino trino --execute 'SELECT * FROM iceberg.gold.trino_daily_sales LIMIT 10'
```

Open Airflow at `http://localhost:8080` with `admin` / `admin`; Trino is at
`http://localhost:8081`. Run the initial DAG parse check inside the scheduler:

```sh
docker compose -f local/compose.yaml run --rm --no-deps --entrypoint pytest airflow-scheduler /opt/airflow/tests
```

Task logs are written to LocalStack S3 at `s3://airflow-lab/airflow-logs` and
buffered locally in `airflow/logs/` (ignored by Git). Stop services with
`docker compose -f local/compose.yaml down`. Add `-v` only when resetting the
local Airflow database and LocalStack data is intentional.
