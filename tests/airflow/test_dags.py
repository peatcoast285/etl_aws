from airflow.models import DagBag


def test_lab_dags_parse_once():
    dag_bag = DagBag(dag_folder="/opt/airflow/dags/lab")

    assert not dag_bag.import_errors
    assert set(dag_bag.dag_ids) == {"orders_to_iceberg", "retail_iceberg_etl"}
    assert "validate_with_trino" in dag_bag.dags["retail_iceberg_etl"].task_ids
    assert "ds" in dag_bag.dags["retail_iceberg_etl"].get_task("stage_source_a").op_kwargs
    assert "dag_run.start_date" in dag_bag.dags["retail_iceberg_etl"].get_task("publish_openlineage").op_kwargs["event_time"]
