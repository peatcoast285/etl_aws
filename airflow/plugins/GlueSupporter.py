from dataclasses import dataclass


@dataclass(frozen=True)
class GlueSupporter:
    job_name: str = "retail_iceberg_etl_glue5"
    role_arn: str = "arn:aws:iam::000000000000:role/local-glue-role"

    def create_job_kwargs(self) -> dict[str, object]:
        return {
            "GlueVersion": "5.0",
            "WorkerType": "G.1X",
            "NumberOfWorkers": 2,
            "DefaultArguments": {
                "--datalake-formats": "iceberg",
                "--conf": "spark.driver.extraJavaOptions=-Daws.endpointUrl=http://localstack:4566 -Daws.endpointUrl.glue=http://localstack:4566",
            },
        }
