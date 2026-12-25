"""Tests for the asynchronous endpoints, with a local mock server."""

import asyncio
from urllib.parse import urlparse

import pytest
from aiohttp import web
from aiohttp.test_utils import TestServer

import aiod
from aiod import config
from aiod.calls.urls import server_url

pytestmark = pytest.mark.async_api


class _MockApi:
    """In-memory GET API used by the async endpoint tests."""

    def __init__(self):
        self._gets = {}

    def get(self, url, payload, status=200):
        parsed = urlparse(url)
        self._gets[(parsed.path, parsed.query)] = (status, payload)

    async def handle(self, request):
        key = (request.path, request.query_string)
        if key not in self._gets:
            return web.json_response(
                {"detail": f"not mocked: {request.path_qs}"}, status=404
            )
        status, payload = self._gets[key]
        return web.json_response(payload, status=status)


async def _with_mock_api(callback):
    mock_api = _MockApi()
    app = web.Application()
    app.router.add_get("/{path:.*}", mock_api.handle)

    server = TestServer(app)
    await server.start_server()
    previous_api_server = config.api_server
    config.api_server = str(server.make_url("/"))
    try:
        return await callback(mock_api)
    finally:
        config.api_server = previous_api_server
        await server.close()


def test_endpoint_get_asset_async(asset_name):
    async def run(mock_api):
        mock_api.get(
            f"{server_url()}{asset_name}/1",
            payload={"resource": "fake_details"},
            status=200,
        )
        mock_api.get(
            f"{server_url()}{asset_name}/3",
            payload={"resource": "fake_details_2"},
            status=200,
        )

        endpoint = getattr(aiod, asset_name)
        return await endpoint.get_assets_async(identifiers=[1, 3], data_format="json")

    metadata = asyncio.run(_with_mock_api(run))
    assert metadata == [
        {"resource": "fake_details"},
        {"resource": "fake_details_2"},
    ]


def test_endpoint_get_list_async(asset_name):
    async def run(mock_api):
        mock_api.get(
            f"{server_url()}{asset_name}?offset=0&limit=2",
            payload=[{"resource_1": "info"}, {"resource_2": "info"}],
            status=200,
        )
        mock_api.get(
            f"{server_url()}{asset_name}?offset=2&limit=1",
            payload=[{"resource_3": "info"}],
            status=200,
        )

        endpoint = getattr(aiod, asset_name)
        return await endpoint.get_list_async(
            offset=0, limit=3, batch_size=2, data_format="json"
        )

    metadata = asyncio.run(_with_mock_api(run))
    assert metadata == [
        {"resource_1": "info"},
        {"resource_2": "info"},
        {"resource_3": "info"},
    ]
