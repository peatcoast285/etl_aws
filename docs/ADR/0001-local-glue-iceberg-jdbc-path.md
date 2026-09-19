---
status: accepted
---

# Use a local Glue-to-Iceberg JDBC verification path

The completed local lab keeps DAGs thin: Airflow stages the Olist fixtures in LocalStack S3, starts the Glue 5 Spark job, and validates the resulting `gold.daily_sales` table through Trino. Glue writes Iceberg v2 Parquet/ZSTD tables to the LocalStack warehouse while PostgreSQL holds the JDBC catalog, so the verified path is Airflow → Glue → Iceberg → Trino without treating the LocalStack Glue catalog as the Iceberg catalog. This proves the intended local integration seam; it does not claim AWS-runtime verification.
