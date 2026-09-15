from qt_data_pipeline.pipelines.retail_iceberg_etl import glue_job


DAG_ID = "retail_iceberg_etl"
SOURCE_BUCKET = "{{ var.json.pipeline_runtime.source_bucket }}"
