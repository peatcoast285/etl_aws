from pathlib import Path

from pendulum import datetime

from airflow import DAG
from airflow.operators.python import PythonOperator
from airflow.providers.amazon.aws.hooks.s3 import S3Hook
from airflow.providers.amazon.aws.operators.glue import GlueJobOperator
from GlueSupporter import GlueSupporter
from IcebergConnection import IcebergConnection


DATA_DIR = Path("/opt/airflow/data/source_a")


def stage_source_data(ds: str) -> None:
    hook = S3Hook(aws_conn_id="aws_localstack")
    for dataset in ("customers", "products", "orders"):
        hook.load_file(
            filename=str(DATA_DIR / f"{dataset}.csv"),
            key=f"source_a/{dataset}/ingest_date={ds}/{dataset}.csv",
            bucket_name="airflow-lab",
            replace=True,
        )


iceberg = IcebergConnection()
glue = GlueSupporter()

with DAG(
    dag_id="retail_iceberg_etl",
    start_date=datetime(2024, 1, 1, tz="UTC"),
    schedule=None,
    catchup=False,
    tags=["airflow-lab", "glue", "iceberg"],
) as dag:
    stage = PythonOperator(task_id="stage_source_a", python_callable=stage_source_data)
    transform = GlueJobOperator(
        task_id="transform_to_iceberg",
        job_name=glue.job_name,
        script_location="/opt/airflow/spark/jobs/retail_iceberg_etl.py",
        s3_bucket="airflow-lab",
        iam_role_arn=glue.role_arn,
        create_job_kwargs=glue.create_job_kwargs(),
        script_args=iceberg.glue_arguments(),
        aws_conn_id="aws_localstack",
        region_name="us-east-1",
        replace_script_file=True,
        update_config=True,
        wait_for_completion=True,
    )

    stage >> transform
