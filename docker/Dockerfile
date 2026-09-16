FROM apache/airflow:3.3.1-python3.12

ENV PYTHONPATH=/opt/airflow/dags

ADD --checksum=sha256:157963d60ae66d607e09466e8c0cdf8087e9cb20d0159899ffca96bca2528460 --chown=airflow:root https://repo1.maven.org/maven2/org/postgresql/postgresql/42.7.7/postgresql-42.7.7.jar /opt/airflow/lib/postgresql-42.7.7.jar

COPY docker/requirements.txt /requirements.txt
RUN pip install --no-cache-dir -r /requirements.txt

COPY --chown=airflow:root pyproject.toml /opt/airflow/
COPY --chown=airflow:root src /opt/airflow/src
RUN pip install --no-cache-dir --no-build-isolation /opt/airflow
