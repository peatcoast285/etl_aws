from pendulum import datetime

from airflow import DAG
from airflow.providers.standard.operators.bash import BashOperator
from lab.orders_to_iceberg.config import DAG_ID


with DAG(
    dag_id=DAG_ID,
    start_date=datetime(2024, 1, 1, tz="UTC"),
    schedule=None,
    catchup=False,
    tags=["airflow-lab", "local"],
) as dag:
    start = BashOperator(task_id="start", bash_command="true")
    complete = BashOperator(task_id="complete", bash_command="true")

    start >> complete
