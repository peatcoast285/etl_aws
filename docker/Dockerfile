FROM apache/airflow:3.3.1-python3.12

ENV PYTHONPATH=/opt/airflow/dags

COPY docker/requirements.txt /requirements.txt
RUN pip install --no-cache-dir -r /requirements.txt

COPY --chown=airflow:root pyproject.toml /opt/airflow/
COPY --chown=airflow:root src /opt/airflow/src
RUN pip install --no-cache-dir --no-build-isolation /opt/airflow
