import json
from urllib.request import Request, urlopen


def query(endpoint: str, sql: str) -> list[list[object]]:
    request = Request(
        f"{endpoint.rstrip('/')}/v1/statement",
        data=sql.encode(),
        headers={"X-Trino-User": "airflow"},
    )
    rows = []
    while request:
        with urlopen(request, timeout=30) as response:
            result = json.load(response)
        if "error" in result:
            raise RuntimeError(result["error"]["message"])
        rows.extend(result.get("data", []))
        request = Request(result["nextUri"], headers={"X-Trino-User": "airflow"}) if result.get("nextUri") else None
    return rows


def validate_daily_sales(endpoint: str, catalog: str, minimum_rows: str) -> None:
    tables = {row[0] for row in query(endpoint, f"SHOW TABLES FROM {catalog}.gold")}
    if "daily_sales" not in tables:
        raise ValueError("daily_sales is not visible in Trino")

    columns = dict(
        query(
            endpoint,
            f"SELECT column_name, data_type FROM {catalog}.information_schema.columns "
            "WHERE table_schema = 'gold' AND table_name = 'daily_sales'",
        )
    )
    expected = {
        "order_date": "date",
        "order_count": "bigint",
        "item_count": "bigint",
        "gross_sales": "decimal(14,2)",
    }
    if columns != expected:
        raise ValueError(f"unexpected daily_sales schema: {columns}")

    row_count = int(query(endpoint, f"SELECT count(*) FROM {catalog}.gold.daily_sales")[0][0])
    if row_count < int(minimum_rows):
        raise ValueError(f"daily_sales row count {row_count} is below {minimum_rows}")
