import json
from unittest.mock import patch

from qt_data_pipeline.airflow.openlineage import publish_retail_lineage


def test_publish_retail_lineage_posts_expected_assets():
    with patch("qt_data_pipeline.airflow.openlineage.urlopen") as urlopen:
        urlopen.return_value.__enter__.return_value = None
        publish_retail_lineage("http://datahub:8080", "run-1", "2026-09-19T00:00:00Z")

    request = urlopen.call_args.args[0]
    payload = json.loads(request.data)
    assert request.full_url == "http://datahub:8080/openapi/openlineage/api/v1/lineage"
    assert payload["job"] == {"namespace": "airflow", "name": "retail_iceberg_etl"}
    assert len(payload["outputs"]) == 5


def test_publish_retail_lineage_skips_when_not_configured():
    with patch("qt_data_pipeline.airflow.openlineage.urlopen") as urlopen:
        publish_retail_lineage("", "run-1", "2026-09-19T00:00:00Z")

    urlopen.assert_not_called()
