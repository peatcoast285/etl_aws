---
status: accepted
---

# Publish local pipeline lineage through DataHub OpenLineage

The local lab publishes one OpenLineage COMPLETE event only after Trino validates the Iceberg output, using a deterministic UUID derived from the Airflow run ID. DataHub receives S3 inputs and Iceberg/Trino outputs for `retail_iceberg_etl`; it provides discovery and lineage only, while PostgreSQL remains the Iceberg JDBC catalog. This is local semantic verification, not AWS-runtime verification.
