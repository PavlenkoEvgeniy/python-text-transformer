"""GitHub Releases adapter for the update check.

This module is the only place in the project that opens a network connection.
"""

from __future__ import annotations

import json
import urllib.request
from collections.abc import Callable
from typing import Any

from ..domain.release import Release, ReleaseAsset

REPOSITORY = "PavlenkoEvgeniy/python-text-transformer"
API_URL = f"https://api.github.com/repos/{REPOSITORY}/releases/latest"
RELEASES_PAGE = f"https://github.com/{REPOSITORY}/releases/latest"

REQUEST_TIMEOUT_SECONDS = 6.0
MAX_RESPONSE_BYTES = 1_000_000
USER_AGENT = "TextTransformer"

Opener = Callable[..., Any]


class ReleaseFeedError(ValueError):
    """Raised when a release response cannot be understood."""


def parse_release_payload(payload: object) -> Release:
    """Turn a GitHub ``releases/latest`` payload into a :class:`Release`.

    Raises:
        ReleaseFeedError: when the payload has no usable tag.
    """
    if not isinstance(payload, dict):
        raise ReleaseFeedError("the release payload is not an object")

    tag = payload.get("tag_name")
    if not isinstance(tag, str) or not tag.strip():
        raise ReleaseFeedError("the release payload has no tag")

    page_url = payload.get("html_url")
    if not isinstance(page_url, str) or not page_url.startswith("https://"):
        page_url = RELEASES_PAGE

    return Release(
        tag=tag.strip(),
        page_url=page_url,
        assets=_parse_assets(payload.get("assets")),
    )


def _parse_assets(raw_assets: object) -> tuple[ReleaseAsset, ...]:
    if not isinstance(raw_assets, list):
        return ()
    assets: list[ReleaseAsset] = []
    for item in raw_assets:
        if not isinstance(item, dict):
            continue
        name = item.get("name")
        url = item.get("browser_download_url")
        if (
            isinstance(name, str)
            and name
            and isinstance(url, str)
            and url.startswith("https://")
        ):
            assets.append(ReleaseAsset(name=name, url=url))
    return tuple(assets)


class GitHubReleaseFeed:
    """Read the project's latest release from the public GitHub API."""

    def __init__(
        self,
        api_url: str = API_URL,
        timeout: float = REQUEST_TIMEOUT_SECONDS,
        opener: Opener = urllib.request.urlopen,
    ) -> None:
        self._api_url = api_url
        self._timeout = timeout
        self._opener = opener

    def latest_release(self) -> Release:
        request = urllib.request.Request(
            self._api_url,
            headers={
                "Accept": "application/vnd.github+json",
                "User-Agent": USER_AGENT,
            },
        )
        with self._opener(request, timeout=self._timeout) as response:
            body = response.read(MAX_RESPONSE_BYTES)

        try:
            payload = json.loads(body.decode("utf-8"))
        except (UnicodeDecodeError, json.JSONDecodeError) as error:
            raise ReleaseFeedError("the release payload is not valid JSON") from error
        return parse_release_payload(payload)
