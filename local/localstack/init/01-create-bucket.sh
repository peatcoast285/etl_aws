#!/bin/sh
AWS_ENDPOINT_URL=http://localhost:4566 awslocal s3api head-bucket --bucket airflow-lab 2>/dev/null || AWS_ENDPOINT_URL=http://localhost:4566 awslocal s3 mb s3://airflow-lab
