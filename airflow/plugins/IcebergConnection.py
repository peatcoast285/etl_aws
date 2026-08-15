from dataclasses import dataclass


@dataclass(frozen=True)
class IcebergConnection:
    warehouse: str = "s3://airflow-lab/iceberg/warehouse"
    catalog_name: str = "glue_catalog"

    def glue_arguments(self) -> dict[str, str]:
        return {
            "--warehouse": self.warehouse,
            "--catalog-name": self.catalog_name,
            "--source-prefix": "s3://airflow-lab/source_a",
        }
