from dataclasses import dataclass


@dataclass(frozen=True)
class GlueJobConfig:
    """Glue job settings shared by a pipeline DAG and its configuration."""

    job_name: str
    script_location: str
    s3_bucket: str
    iam_role_arn: str
    script_args: dict[str, str]
    create_job_kwargs: dict[str, object]

    def operator_kwargs(self) -> dict[str, object]:
        return {
            "job_name": self.job_name,
            "script_location": self.script_location,
            "s3_bucket": self.s3_bucket,
            "iam_role_arn": self.iam_role_arn,
            "script_args": self.script_args,
            "create_job_kwargs": self.create_job_kwargs,
            "replace_script_file": True,
            "update_config": True,
            "wait_for_completion": True,
        }
