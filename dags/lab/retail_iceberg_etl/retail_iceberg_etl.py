from pathlib import Path

from pendulum import datetime

from airflow import DAG
from airflow.providers.amazon.aws.hooks.s3 import S3Hook
from airflow.providers.amazon.aws.operators.glue import GlueJobOperator
from airflow.providers.standard.operators.python import PythonOperator
from lab.retail_iceberg_etl.config import DAG_ID, SOURCE_BUCKET, glue_job


DATA_DIR = Path("/opt/airflow/data/source_a")


def stage_source_data(ds: str, bucket_name: str) -> None:
    hook = S3Hook(aws_conn_id="aws_localstack")
    for dataset in ("customers", "products", "orders"):
        hook.load_file(
            filename=str(DATA_DIR / f"{dataset}.csv"),
            key=f"source_a/{dataset}/ingest_date={ds}/{dataset}.csv",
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
        op_kwargs={"bucket_name": SOURCE_BUCKET},
    )
    transform = GlueJobOperator(
        task_id="transform_to_iceberg",
        aws_conn_id="aws_localstack",
        **glue_job.operator_kwargs(),
    )

    stage >> transform
