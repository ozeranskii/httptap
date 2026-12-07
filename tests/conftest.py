from collections.abc import Iterator

import httpx
import pytest
from faker import Faker

from tests.httpx_mock import HTTPXMock


@pytest.fixture(autouse=True)
def clear_proxy_env_vars(monkeypatch: pytest.MonkeyPatch) -> None:
    """Clear proxy environment variables for all tests to ensure consistent behavior."""
    proxy_vars = [
        "HTTP_PROXY",
        "HTTPS_PROXY",
        "ALL_PROXY",
        "NO_PROXY",
        "http_proxy",
        "https_proxy",
        "all_proxy",
        "no_proxy",
    ]
    for var in proxy_vars:
        monkeypatch.delenv(var, raising=False)


@pytest.fixture
def faker() -> Faker:
    return Faker()


@pytest.fixture
def httpx_mock(monkeypatch: pytest.MonkeyPatch) -> Iterator[HTTPXMock]:
    mock = HTTPXMock()
    monkeypatch.setattr(
        httpx.HTTPTransport,
        "handle_request",
        lambda _transport, request: mock.handle_request(request),
    )
    yield mock
    mock.assert_all_used()
