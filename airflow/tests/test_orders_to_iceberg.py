from airflow.models import DagBag


def test_orders_to_iceberg_dag_parses():
    dag_bag = DagBag(dag_folder="/opt/airflow/dags", include_examples=False)

    assert not dag_bag.import_errors
    assert dag_bag.get_dag("orders_to_iceberg") is not None
    assert dag_bag.get_dag("retail_iceberg_etl") is not None
    assert dag_bag.get_dag("trino_daily_sales") is not None
