from pendulum import datetime

from airflow import DAG
from airflow.operators.empty import EmptyOperator
from lab.orders_to_iceberg.config import DAG_ID


with DAG(
    dag_id=DAG_ID,
    start_date=datetime(2024, 1, 1, tz="UTC"),
    schedule=None,
    catchup=False,
    tags=["airflow-lab", "local"],
) as dag:
    start = EmptyOperator(task_id="start")
    complete = EmptyOperator(task_id="complete")

    start >> complete
