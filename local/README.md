# Local development

The local runtime is owned by
[infra_etl_aws](https://github.com/peatcoast285/infra_etl_aws). Follow its
first-time environment and Terraform setup, keeping both repositories side
by side. Then run from `infra_etl_aws`:

```sh
make core-up              # Core pipeline services
# Or: make up             # Full profile with DataHub, GitOps, and monitoring
```

The checked-in Olist-based fixtures are ready to use. Regenerate them from
`etl_aws` before startup only when needed:

```sh
python3 scripts/prepare_source_data.py
```

Open Airflow at <http://localhost:8082> with `admin` / `admin` and run
`retail_iceberg_etl`. It uploads `data/source_a/*.csv` to
`s3://airflow-lab/source_a/<dataset>/ingest_date=.../` and launches the
LocalStack Pro Glue job. The job creates `silver.customers`,
`silver.products`, `silver.orders`, `gold.daily_sales`, and
`gold.customer_summary` in the PostgreSQL JDBC Iceberg catalog.
Iceberg stores Parquet/ZSTD data and metadata under
`s3://airflow-lab/iceberg/warehouse/`.

Query from `infra_etl_aws` in core mode:

```sh
docker compose -p qt-data-platform --env-file local/.env -f local/compose.yaml exec trino trino \
  --execute 'SELECT * FROM iceberg.gold.daily_sales LIMIT 10'
```

In full mode:

```sh
kubectl --context k3d-qt-data -n trino exec deployment/trino -- trino \
  --execute 'SELECT * FROM iceberg.gold.daily_sales LIMIT 10'
```

Trino is at <http://localhost:8081>. After startup builds the Airflow image,
run the tests from `etl_aws` with read-only source mounts:

```sh
docker run --rm --network none --entrypoint pytest \
  -e PYTHONPATH=/workspace/src:/opt/airflow/dags \
  -v "$PWD:/workspace:ro" -v "$PWD/dags:/opt/airflow/dags:ro" \
  -w /workspace qt-data-airflow:3.3.1 -p no:cacheprovider tests/airflow
```

Task logs are written to LocalStack S3 at `s3://airflow-lab/airflow-logs`.
Use `make down` from `infra_etl_aws` for normal shutdown; `make reset`
deletes the local state.
