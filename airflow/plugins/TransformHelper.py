from datetime import date


class TransformHelper:
    @staticmethod
    def source_prefix(dataset: str, run_date: str | None = None) -> str:
        partition_date = run_date or date.today().isoformat()
        return f"s3://airflow-lab/source_a/{dataset}/ingest_date={partition_date}"
