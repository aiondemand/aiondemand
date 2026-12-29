from pathlib import Path

import pytest
import responses

import aiod
from aiod.calls.calls import counts as resource_counts
from aiod.calls.urls import server_url
from aiod.calls.utils import ServerError
from aiod.configuration import config

resources_path = Path(__file__).parent / "resources"


def test_counts():
    with responses.RequestsMock() as mocked_requests:
        with open(resources_path / "counts.json") as f:
            res_body = f.read()
        config.version = "v1"
        mocked_requests.add(
            responses.GET,
            url=f"{server_url()}counts",
            body=res_body,
            status=200,
        )
        counts = aiod.counts(data_format="json")

        assert isinstance(counts, dict)
        assert "datasets" in counts


def test_counts_raises_on_server_error():
    with responses.RequestsMock() as mocked_requests:
        config.version = "v1"
        mocked_requests.add(
            responses.GET,
            url=f"{server_url()}counts",
            json={"detail": "Not Found"},
            status=404,
        )
        with pytest.raises(ServerError, match=r"\[404\] Not Found"):
            aiod.counts(data_format="json")


def test_resource_counts_raises_on_server_error():
    with responses.RequestsMock() as mocked_requests:
        config.version = "v1"
        mocked_requests.add(
            responses.GET,
            url=f"{server_url()}counts/datasets?detailed=false",
            json={"detail": "Internal Server Error"},
            status=500,
        )
        with pytest.raises(ServerError, match=r"\[500\] Internal Server Error"):
            resource_counts(asset_type="datasets")
