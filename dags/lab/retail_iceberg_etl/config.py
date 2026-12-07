from qt_data_pipeline.airflow.glue_job_operator import GlueJobConfig


DAG_ID = "retail_iceberg_etl"
SOURCE_BUCKET = "{{ var.json.pipeline_runtime.source_bucket }}"
RUNTIME = "{{ var.json.pipeline_runtime"

glue_job = GlueJobConfig(
    job_name="retail_iceberg_etl_glue5",
    script_location="/opt/airflow/src/qt_data_pipeline/spark/jobs/retail_iceberg_etl.py",
    s3_bucket=RUNTIME + ".source_bucket }}",
    iam_role_arn=RUNTIME + ".glue_role_arn }}",
    script_args={
        "--warehouse": RUNTIME + ".warehouse_uri }}",
        "--catalog-name": RUNTIME + ".catalog_name }}",
        "--source-prefix": RUNTIME + ".source_prefix }}",
        "--endpoint-url": RUNTIME + ".glue_endpoint_url }}",
        "--jdbc-uri": RUNTIME + ".jdbc_uri }}",
        "--jdbc-user": RUNTIME + ".jdbc_user }}",
        "--jdbc-password": RUNTIME + ".jdbc_password }}",
        "--target-file-size-bytes": RUNTIME + ".target_file_size_bytes }}",
        "--aws-access-key-id": RUNTIME + ".aws_access_key_id }}",
        "--aws-secret-access-key": RUNTIME + ".aws_secret_access_key }}",
    },
    create_job_kwargs={
        "GlueVersion": "5.0",
        "WorkerType": "G.1X",
        "NumberOfWorkers": 2,
        "DefaultArguments": {
            "--datalake-formats": "iceberg",
            "--extra-jars": RUNTIME + ".jdbc_driver_s3_uri }}",
            "--conf": (
                "spark.driver.extraJavaOptions=-Daws.endpointUrl="
                + RUNTIME
                + ".glue_endpoint_url }} -Daws.endpointUrl.glue="
                + RUNTIME
                + ".glue_endpoint_url }}"
            ),
        },
    },
)
