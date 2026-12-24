"""Tests for the asynchronous endpoints, with mocked server responses."""

import asyncio

import pytest
from aioresponses import aioresponses

import aiod
from aiod.calls.urls import server_url

pytestmark = pytest.mark.async_api


def test_endpoint_get_asset_async(asset_name):
    loop = asyncio.new_event_loop()
    asyncio.set_event_loop(loop)

    with aioresponses() as mocked_responses:
        mocked_responses.get(
            f"{server_url()}{asset_name}/1",
            payload={"resource": "fake_details"},
            status=200,
        )
        mocked_responses.get(
            f"{server_url()}{asset_name}/3",
            payload={"resource": "fake_details_2"},
            status=200,
        )

        endpoint = getattr(aiod, asset_name)
        metadata = loop.run_until_complete(
            endpoint.get_assets_async(identifiers=[1, 3], data_format="json")
        )
        assert metadata == [
            {"resource": "fake_details"},
            {"resource": "fake_details_2"},
        ]


def test_endpoint_get_list_async(asset_name):
    loop = asyncio.new_event_loop()
    asyncio.set_event_loop(loop)

    with aioresponses() as mocked_responses:
        mocked_responses.get(
            f"{server_url()}{asset_name}?offset=0&limit=2",
            payload=[{"resource_1": "info"}, {"resource_2": "info"}],
            status=200,
        )
        mocked_responses.get(
            f"{server_url()}{asset_name}?offset=2&limit=1",
            payload=[{"resource_3": "info"}],
            status=200,
        )

        endpoint = getattr(aiod, asset_name)
        metadata = loop.run_until_complete(
            endpoint.get_list_async(offset=0, limit=3, batch_size=2, data_format="json")
        )
        assert metadata == [
            {"resource_1": "info"},
            {"resource_2": "info"},
            {"resource_3": "info"},
        ]
