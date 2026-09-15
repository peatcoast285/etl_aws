FROM apache/airflow:2.10.5-python3.12

COPY docker/requirements.txt /requirements.txt
RUN pip install --no-cache-dir -r /requirements.txt

COPY --chown=airflow:root pyproject.toml /opt/airflow/
COPY --chown=airflow:root src /opt/airflow/src
RUN pip install --no-cache-dir --no-build-isolation /opt/airflow
