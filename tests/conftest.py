import inspect
import json
import re
from http import HTTPStatus

import pytest
import responses
from aiohttp import ClientResponse

import aiod.authentication.authentication as authentication
from aiod import config


class _CompletedStreamWriter:
    """Minimal stand-in for aiohttp's stream writer in mocked responses."""

    output_size = 0


def _install_aiohttp_314_client_response_compat():
    """Allow aioresponses to construct ClientResponse on aiohttp 3.14+.

    aiohttp 3.14 made ``stream_writer`` a required keyword-only argument of
    ``ClientResponse.__init__``. ``aioresponses`` 0.7.9 still constructs
    responses without it, which breaks the async API tests. See GitHub
    issue #283.
    """
    parameters = inspect.signature(ClientResponse.__init__).parameters
    stream_writer = parameters.get("stream_writer")
    if stream_writer is None or stream_writer.default is not inspect.Parameter.empty:
        return

    original_init = ClientResponse.__init__

    def _compatible_init(self, *args, **kwargs):
        kwargs.setdefault("stream_writer", _CompletedStreamWriter())
        return original_init(self, *args, **kwargs)

    ClientResponse.__init__ = _compatible_init


_install_aiohttp_314_client_response_compat()

asset_names = [
    "case_studies",
    "computational_assets",
    "contacts",
    "datasets",
    "educational_resources",
    "events",
    "experiments",
    "ml_models",
    "news",
    "organisations",
    "persons",
    "platforms",
    "projects",
    "publications",
    "services",
    "teams",
]

assets_with_search = [
    "datasets",
    "events",
    "experiments",
    "ml_models",
    "news",
    "organisations",
    "projects",
    "publications",
    "services",
]


@pytest.fixture(params=asset_names)
def asset_name(request):
    return request.param


@pytest.fixture(params=assets_with_search)
def asset_with_search(request):
    return request.param


@pytest.fixture(autouse=True)
def setup_test_configuration(request):
    if "server" in request.keywords:
        return
    # User defaults are autoloaded, so we override them.
    config.api_server = "http://not.set/"
    config.version = "not_set"
    config.auth_server = "http://not.set/"
    config.realm = "not_set"
    config.client_id = "not_set"


@pytest.fixture(autouse=True)
def mocked_keycloak_server():
    url = "http://not.set/realms/not_set/protocol/openid-connect/token"

    def validate_refresh_token(request):
        match = re.match(
            r"client_id=(\w+)&grant_type=(\w+)&refresh_token=(\w+)", request.body
        )
        assert match, "Request type not yet added to mock."
        client, grant_type, token = match.groups()
        match (client, grant_type, token):
            case _, "refresh_token", "invalid":
                error = {
                    "error": "invalid_grant",
                    "error_description": "Invalid refresh token",
                }
                return HTTPStatus.BAD_REQUEST, {}, json.dumps(error)
            case _, "refresh_token", "expired":
                error = {
                    "error": "invalid_grant",
                    "error_description": "Offline user session not found",
                }
                return HTTPStatus.BAD_REQUEST, {}, json.dumps(error)
            case _, "refresh_token", "valid":
                body = {
                    "access_token": "valid_access",
                    "refresh_token": "valid",
                    "expires_in": 30,
                }
                return HTTPStatus.OK, {}, json.dumps(body)
            case unknown:
                raise RuntimeError(f"Unknown request payload: {unknown}")

    responses.add_callback(
        responses.POST,
        url,
        callback=validate_refresh_token,
    )
    yield


@pytest.fixture(autouse=True)
def no_token():
    # User token is autoloaded, so we override it.
    authentication._token = None


@pytest.fixture
def expired_refresh_token():
    authentication._token = authentication.Token(
        refresh_token="expired",
    )


@pytest.fixture
def valid_refresh_token():
    authentication._token = authentication.Token(
        refresh_token="valid",
    )


@pytest.fixture
def invalid_refresh_token():
    authentication._token = authentication.Token(
        refresh_token="invalid",
    )
