DAG_ID = "trino_daily_sales"

SQL = """
CREATE OR REPLACE TABLE iceberg.gold.trino_daily_sales AS
SELECT order_date, order_count, item_count, gross_sales
FROM iceberg.gold.daily_sales
"""
