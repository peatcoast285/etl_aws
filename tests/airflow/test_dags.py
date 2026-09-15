from airflow.models import DagBag


def test_lab_dags_parse_once():
    dag_bag = DagBag(dag_folder="/opt/airflow/dags/lab", include_examples=False)

    assert not dag_bag.import_errors
    assert set(dag_bag.dag_ids) == {"orders_to_iceberg", "retail_iceberg_etl", "trino_daily_sales"}
