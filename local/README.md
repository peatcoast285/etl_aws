# Local development

The complete local runtime is owned by the sibling `infra_qt_data` repository:

```sh
cd ../infra_qt_data
make up
make airflow-up
```

Generate the public Olist-based fixtures before starting the retail DAG:

```sh
python scripts/prepare_source_data.py
```

Run `retail_iceberg_etl` in Airflow to upload `data/source_a/*.csv` to
`s3://airflow-lab/source_a/<dataset>/ingest_date=.../` and launch the
LocalStack Pro Glue job. It creates Parquet/ZSTD Iceberg v2 tables in the
PostgreSQL JDBC catalog: `silver.customers`, `silver.products`, `silver.orders`,
`gold.daily_sales`, and `gold.customer_summary`. Iceberg manages each table's
`data/` and `metadata/` objects below `s3://airflow-lab/iceberg/warehouse/`.

After it succeeds, query the Iceberg result through Trino from the host:

```sh
docker compose -p qt-data-platform --env-file local/.env -f local/compose.yaml exec trino trino --execute 'SELECT * FROM iceberg.gold.daily_sales LIMIT 10'
```

Open Airflow at `http://localhost:8080` with `admin` / `admin`; Trino is at
`http://localhost:8081`. Run the initial DAG parse check inside the scheduler:

```sh
docker compose -f local/compose.yaml run --rm --no-deps --entrypoint pytest airflow-scheduler /opt/airflow/tests
```

Task logs are written to LocalStack S3 at `s3://airflow-lab/airflow-logs`.
Use `make down` from `infra_qt_data` for normal shutdown and `make reset` only
when deleting the local state is intentional.
