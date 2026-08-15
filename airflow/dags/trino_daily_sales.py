import json
from urllib.request import Request, urlopen

from pendulum import datetime

from airflow import DAG
from airflow.operators.python import PythonOperator


SQL = """
CREATE OR REPLACE TABLE iceberg.gold.trino_daily_sales AS
SELECT order_date, order_count, item_count, gross_sales
FROM iceberg.gold.daily_sales
"""


def execute_trino_sql() -> None:
    request = Request(
        "http://trino:8080/v1/statement",
        data=SQL.encode(),
        headers={"X-Trino-User": "airflow", "X-Trino-Catalog": "iceberg", "X-Trino-Schema": "gold"},
        method="POST",
    )
    with urlopen(request, timeout=30) as response:
        payload = json.load(response)
    while payload.get("nextUri"):
        with urlopen(payload["nextUri"], timeout=30) as response:
            payload = json.load(response)
    if "error" in payload:
        raise RuntimeError(payload["error"]["message"])


with DAG(
    dag_id="trino_daily_sales",
    start_date=datetime(2024, 1, 1, tz="UTC"),
    schedule=None,
    catchup=False,
    tags=["airflow-lab", "trino", "iceberg"],
) as dag:
    transform = PythonOperator(task_id="create_trino_daily_sales", python_callable=execute_trino_sql)
