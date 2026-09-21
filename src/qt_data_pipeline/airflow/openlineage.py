import json
import uuid
from urllib.request import Request, urlopen


def publish_retail_lineage(endpoint: str, run_id: str, event_time: str) -> None:
    if not endpoint:
        return

    payload = {
        "eventType": "COMPLETE",
        "eventTime": event_time,
        "producer": "https://github.com/peatcoast285/poc_qt_spark",
        "run": {"runId": str(uuid.uuid5(uuid.NAMESPACE_URL, run_id))},
        "job": {"namespace": "airflow", "name": "retail_iceberg_etl"},
        "inputs": [
            {"namespace": "s3://airflow-lab", "name": f"source_a/{dataset}"}
            for dataset in ("customers", "products", "orders")
        ],
        "outputs": [
            {"namespace": "trino://iceberg", "name": f"iceberg.{schema}.{table}"}
            for schema, table in (
                ("silver", "customers"),
                ("silver", "products"),
                ("silver", "orders"),
                ("gold", "daily_sales"),
                ("gold", "customer_summary"),
            )
        ],
    }
    request = Request(
        f"{endpoint.rstrip('/')}/openapi/openlineage/api/v1/lineage",
        data=json.dumps(payload).encode(),
        headers={"Content-Type": "application/json"},
        method="POST",
    )
    with urlopen(request, timeout=30):
        pass
