from pathlib import Path

from pendulum import datetime

from airflow import DAG
from airflow.providers.amazon.aws.hooks.s3 import S3Hook
from airflow.providers.amazon.aws.operators.glue import GlueJobOperator
from airflow.providers.standard.operators.python import PythonOperator
from lab.retail_iceberg_etl.config import DAG_ID, SOURCE_BUCKET, glue_job
from qt_data_pipeline.airflow.openlineage import publish_retail_lineage
from qt_data_pipeline.airflow.trino import validate_daily_sales


DATA_DIR = Path("/opt/airflow/data/source_a")
JDBC_DRIVER = Path("/opt/airflow/lib/postgresql-42.7.7.jar")


def stage_source_data(ds: str, bucket_name: str) -> None:
    hook = S3Hook(aws_conn_id="aws_localstack")
    for dataset in ("customers", "products", "orders"):
        hook.load_file(
            filename=str(DATA_DIR / f"{dataset}.csv"),
            key=f"source_a/{dataset}/ingest_date={ds}/{dataset}.csv",
            bucket_name=bucket_name,
            replace=True,
        )
    hook.load_file(
        filename=str(JDBC_DRIVER),
        key=f"artifacts/{JDBC_DRIVER.name}",
        bucket_name=bucket_name,
        replace=True,
    )


with DAG(
    dag_id=DAG_ID,
    start_date=datetime(2024, 1, 1, tz="UTC"),
    schedule=None,
    catchup=False,
    tags=["airflow-lab", "glue", "iceberg"],
) as dag:
    stage = PythonOperator(
        task_id="stage_source_a",
        python_callable=stage_source_data,
        op_kwargs={
            "bucket_name": SOURCE_BUCKET,
            "ds": "{{ (dag_run.logical_date or dag_run.start_date).strftime('%Y-%m-%d') }}",
        },
    )
    transform = GlueJobOperator(
        task_id="transform_to_iceberg",
        aws_conn_id="aws_localstack",
        **glue_job.operator_kwargs(),
    )
    validate = PythonOperator(
        task_id="validate_with_trino",
        python_callable=validate_daily_sales,
        op_kwargs={
            "endpoint": "{{ var.json.pipeline_runtime.trino_endpoint }}",
            "catalog": "{{ var.json.pipeline_runtime.trino_catalog }}",
            "minimum_rows": "{{ var.json.pipeline_runtime.minimum_rows }}",
        },
    )
    publish_lineage = PythonOperator(
        task_id="publish_openlineage",
        python_callable=publish_retail_lineage,
        op_kwargs={
            "endpoint": "{{ var.json.pipeline_runtime.datahub_endpoint }}",
            "run_id": "{{ run_id }}",
            "event_time": "{{ (dag_run.logical_date or dag_run.start_date).isoformat() }}",
        },
    )

    stage >> transform >> validate >> publish_lineage
