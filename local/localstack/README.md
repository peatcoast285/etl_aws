# LocalStack S3 and Glue CLI

All commands below run inside the LocalStack container, so they never call an
AWS account. Start it first:

```sh
docker compose -f local/compose.yaml up -d localstack
```

`awslocal` is an AWS CLI wrapper that already points to LocalStack. The
repository initializer creates `airflow-lab`; commands are intentionally
idempotent where practical.

> **Current repository status:** Glue catalog APIs require LocalStack Pro. The
> Compose stack uses a Pro image and reads `LOCALSTACK_AUTH_TOKEN` from
> `local/.env`; do not commit that file. Without a valid Pro token, use the AWS
> dev account in Phase 1 instead.

## S3

```sh
# List or create buckets
docker compose -f local/compose.yaml exec localstack awslocal s3 ls
docker compose -f local/compose.yaml exec localstack awslocal s3 mb s3://airflow-lab

# Upload, list, download, and inspect an object
docker compose -f local/compose.yaml exec localstack awslocal s3 cp <local-file> s3://airflow-lab/raw/orders.csv
docker compose -f local/compose.yaml exec localstack awslocal s3 ls s3://airflow-lab/raw/ --recursive
docker compose -f local/compose.yaml exec localstack awslocal s3 cp s3://airflow-lab/raw/orders.csv <local-file>
docker compose -f local/compose.yaml exec localstack awslocal s3api head-object --bucket airflow-lab --key raw/orders.csv
```

## Glue Data Catalog

Requires the configured LocalStack Pro environment (see note above). This lab
mounts the host Docker socket into LocalStack so Pro can launch Glue ETL job
containers. Keep this stack local; a future AWS deployment must use IAM roles
and managed Glue runtimes instead.

```sh
# Create and inspect a catalog database
docker compose -f local/compose.yaml exec localstack awslocal glue create-database --database-input '{"Name":"airflow_lab"}'
docker compose -f local/compose.yaml exec localstack awslocal glue get-databases

# Register CSV metadata stored in S3
docker compose -f local/compose.yaml exec localstack awslocal glue create-table --database-name airflow_lab --table-input '{"Name":"orders","TableType":"EXTERNAL_TABLE","StorageDescriptor":{"Columns":[{"Name":"order_id","Type":"string"},{"Name":"customer_id","Type":"string"},{"Name":"amount","Type":"double"}],"Location":"s3://airflow-lab/raw/","InputFormat":"org.apache.hadoop.mapred.TextInputFormat","OutputFormat":"org.apache.hadoop.hive.ql.io.HiveIgnoreKeyTextOutputFormat","SerdeInfo":{"SerializationLibrary":"org.apache.hadoop.hive.serde2.lazy.LazySimpleSerDe","Parameters":{"field.delim":","}}}}'
docker compose -f local/compose.yaml exec localstack awslocal glue get-tables --database-name airflow_lab
docker compose -f local/compose.yaml exec localstack awslocal glue get-table --database-name airflow_lab --name orders
```

To use a host-installed CLI instead, replace `awslocal` with
`aws --endpoint-url=http://localhost:4566 --region us-east-1` and set test
credentials. See the official [S3](https://docs.localstack.cloud/aws/services/s3/),
[Glue](https://docs.localstack.cloud/aws/services/glue/), and
[AWS CLI](https://docs.localstack.cloud/aws/connecting/aws-cli/) guides.

## Cleanup

Only when resetting local data, delete the table/database first, then empty the
bucket:

```sh
docker compose -f local/compose.yaml exec localstack awslocal glue delete-table --database-name airflow_lab --name orders
docker compose -f local/compose.yaml exec localstack awslocal glue delete-database --name airflow_lab
docker compose -f local/compose.yaml exec localstack awslocal s3 rm s3://airflow-lab --recursive
```
