# Local Airflow Iceberg Lab

A local data-engineering lab built with Airflow, LocalStack Pro, Glue/Spark,
Iceberg, and Trino. It processes a small public Olist retail sample into
Parquet-backed silver and gold Iceberg tables.

Lab DAGs live in `dags/lab/<pipeline>/`; reusable Airflow and Spark code is
the installable `qt_data_pipeline` package under `src/`. Each DAG is kept thin
and its pipeline configuration is separate.

## Prerequisites

- Docker Desktop running
- The sibling `infra_qt_data` repository with `local/.env` configured

## Start

```sh
python scripts/prepare_source_data.py
cd ../infra_qt_data
make up
make airflow-up
```

Open Airflow at `http://localhost:8080` (`admin` / `admin`) and trigger
`retail_iceberg_etl`. It stages source CSV files in LocalStack S3 and runs the
Glue 5 job to create:

- `iceberg.silver.customers`, `products`, `orders`
- `iceberg.gold.daily_sales`, `customer_summary`

Trino is available at `127.0.0.1:8081`. For DBeaver use the JDBC URL:

```text
jdbc:trino://127.0.0.1:8081/iceberg/gold
```

Use any username (for example, `dbeaver`) and no password.

This workflow is local semantic verification only. It does not establish AWS
runtime verification.

## Verify

```sh
docker compose -p qt-data-platform --env-file local/.env -f local/compose.yaml exec trino trino \
  --execute 'SELECT * FROM iceberg.gold.daily_sales LIMIT 10'
```

See `local/README.md` for local commands and
`local/localstack/README.md` for S3 and Glue CLI examples.
