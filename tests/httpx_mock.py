"""In-process replacement for ``httpx.HTTPTransport.handle_request`` used by the ``httpx_mock`` fixture.

httptap builds its own ``httpx.HTTPTransport`` subclass and calls ``handle_request``
on it directly, so the requests are answered by patching that method rather than by
injecting a mock transport.
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import TYPE_CHECKING, NoReturn

import httpx

if TYPE_CHECKING:
    from collections.abc import Callable

    from httpx._types import HeaderTypes


def _same_url(registered: httpx.URL, received: httpx.URL) -> bool:
    return registered.copy_with(query=None) == received.copy_with(query=None) and sorted(
        registered.params.multi_items()
    ) == sorted(received.params.multi_items())


@dataclass
class _Registration:
    handler: Callable[[httpx.Request], httpx.Response]
    method: str | None
    url: httpx.URL | None
    used: bool = False

    def matches(self, request: httpx.Request) -> bool:
        if self.method is not None and request.method != self.method:
            return False
        return self.url is None or _same_url(self.url, request.url)


class HTTPXMock:
    """Answers requests from registered responses, exceptions and callbacks.

    Every registration answers exactly one request: the first unused registration
    whose method and URL match wins. A request that matches nothing fails with
    ``httpx.TimeoutException``. On teardown the fixture fails the test if a
    registration was never used or a request was not expected.
    """

    def __init__(self) -> None:
        self._registrations: list[_Registration] = []
        self._requests: list[httpx.Request] = []
        self._unexpected: list[httpx.Request] = []

    def add_callback(
        self,
        callback: Callable[[httpx.Request], httpx.Response],
        *,
        method: str | None = None,
        url: str | None = None,
    ) -> None:
        self._registrations.append(_Registration(callback, method, httpx.URL(url) if url is not None else None))

    def add_response(
        self,
        status_code: int = 200,
        *,
        headers: HeaderTypes | None = None,
        content: bytes | None = None,
        method: str | None = None,
        url: str | None = None,
    ) -> None:
        def respond(_request: httpx.Request) -> httpx.Response:
            return httpx.Response(
                status_code,
                headers=headers,
                content=content,
                extensions={"http_version": b"HTTP/1.1"},
            )

        self.add_callback(respond, method=method, url=url)

    def add_exception(self, exception: BaseException, *, method: str | None = None, url: str | None = None) -> None:
        def fail(request: httpx.Request) -> NoReturn:
            if isinstance(exception, httpx.RequestError):
                exception.request = request
            raise exception

        self.add_callback(fail, method=method, url=url)

    def get_requests(self) -> list[httpx.Request]:
        return list(self._requests)

    def handle_request(self, request: httpx.Request) -> httpx.Response:
        request.read()
        self._requests.append(request)
        for registration in self._registrations:
            if not registration.used and registration.matches(request):
                registration.used = True
                return _unread(registration.handler(request))
        self._unexpected.append(request)
        msg = f"No response registered for {request.method} {request.url}"
        raise httpx.TimeoutException(msg, request=request)

    def assert_all_used(self) -> None:
        unused = [f"- {r.method or 'any method'} {r.url or 'any URL'}" for r in self._registrations if not r.used]
        assert not unused, "Registered but never requested:\n" + "\n".join(unused)
        unexpected = [f"- {r.method} {r.url}" for r in self._unexpected]
        assert not unexpected, "Requested but never registered:\n" + "\n".join(unexpected)


def _unread(response: httpx.Response) -> httpx.Response:
    # httpx.Response(content=...) starts out read; reset it so httptap streams the
    # body from the network stream as it would for a real response.
    response.is_stream_consumed = False
    response.is_closed = False
    if hasattr(response, "_content"):
        del response._content
    return response
