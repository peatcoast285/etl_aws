# etl_aws — Airflow, Spark, and Iceberg ETL lab

A data-engineering lab that stages retail CSV data in S3, transforms it with
Glue/Spark, and publishes Iceberg tables for SQL queries in Trino. Airflow
orchestrates the pipeline; the full local profile also publishes lineage to
DataHub and collects logs and metrics.

The supported workflow runs locally with LocalStack Pro, PostgreSQL, and
k3d. AWS infrastructure definitions live in the companion repository;
local verification does not establish that the platform works on real AWS.

## Repositories and layout

| Repository | Responsibility |
|---|---|
| [etl_aws](https://github.com/peatcoast285/etl_aws) | DAGs, pipeline configuration, reusable Python/Spark code, tests, sample data |
| [infra_etl_aws](https://github.com/peatcoast285/infra_etl_aws) | Terraform, Docker Compose, Kubernetes, GitOps, startup, monitoring, runbooks |

```text
dags/lab/                 Thin Airflow DAGs and per-pipeline configuration
src/qt_data_pipeline/     Installable Airflow helpers and Spark jobs
scripts/                  Source-data preparation
data/source_a/            Olist-based CSV fixtures
tests/airflow/            DAG parsing and lineage tests
docs/                    Platform specification and architecture decisions
```

The Python package name remains `qt_data_pipeline`.

## Local setup

Prerequisites: Docker Desktop, Python 3.12+, a LocalStack Pro token, and the
host tools listed in the
[infrastructure setup guide](https://github.com/peatcoast285/infra_etl_aws#start-check-and-stop).
The full profile needs at least 16 GiB of Docker memory.

Clone both repositories side by side:

```sh
git clone https://github.com/peatcoast285/etl_aws.git
git clone https://github.com/peatcoast285/infra_etl_aws.git
cd infra_etl_aws
git branch --track dev origin/dev
```

Copy `local/.env.example` to `local/.env` if it does not already exist and
fill in the LocalStack token, PostgreSQL bootstrap credentials, and DataHub
system secret. Follow the infrastructure guide to initialize the three
LocalStack-only Terraform roots in order: bootstrap, foundation, data-platform.
Do this before the first platform startup.

Then, from `infra_etl_aws`:

```sh
make core-up              # Airflow, LocalStack, PostgreSQL, and Trino
# Or: make up             # Full profile, including DataHub and observability
```

The committed retail CSV fixtures are ready to use. To regenerate them from
the public Olist sample, run `python3 scripts/prepare_source_data.py` from
`etl_aws` before startup; this downloads the source CSVs and replaces the
local fixtures.

## Run and query

Open Airflow at <http://localhost:8082> (`admin` / `admin`) and trigger
`retail_iceberg_etl`. It stages CSV files in LocalStack S3 and runs the Glue
job to create Parquet/ZSTD Iceberg v2 tables backed by a PostgreSQL JDBC catalog:

- `iceberg.silver.customers`, `products`, `orders`
- `iceberg.gold.daily_sales`, `customer_summary`

In core mode, query from the `infra_etl_aws` directory:

```sh
docker compose -p qt-data-platform --env-file local/.env -f local/compose.yaml exec trino trino \
  --execute 'SELECT * FROM iceberg.gold.daily_sales LIMIT 10'
```

In full mode, use Kubernetes Trino:

```sh
kubectl --context k3d-qt-data -n trino exec deployment/trino -- trino \
  --execute 'SELECT * FROM iceberg.gold.daily_sales LIMIT 10'
```

Trino is also available at `127.0.0.1:8081`. For DBeaver, use
`jdbc:trino://127.0.0.1:8081/iceberg/gold` with any username and no password.
Use `make down` in `infra_etl_aws` to stop the lab and retain data.

## Development and tests

The Airflow image installs this repository's Python package and test tools.
After startup has built `qt-data-airflow:3.3.1`, run from `etl_aws` in an
isolated container with the source, DAGs, and tests mounted read-only:

```sh
docker run --rm --network none --entrypoint pytest \
  -e PYTHONPATH=/workspace/src:/opt/airflow/dags \
  -v "$PWD:/workspace:ro" -v "$PWD/dags:/opt/airflow/dags:ro" \
  -w /workspace qt-data-airflow:3.3.1 -p no:cacheprovider tests/airflow
```

See the [platform specification](docs/specs/qt-data-platform.md),
[architecture decisions](docs/ADR/README.md), and [local guide](local/README.md).

## Data and credentials

Retail fixtures are derived from the public Olist dataset; the download
source is recorded in [prepare_source_data.py](scripts/prepare_source_data.py).
Review the upstream dataset terms before redistributing derived data.
Keep real credentials, `local/.env`, and generated state out of Git.
The documented default accounts and `test` AWS keys belong to the local
lab, which is not hardened for public network exposure.
