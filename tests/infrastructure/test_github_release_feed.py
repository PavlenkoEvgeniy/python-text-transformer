"""Tests for the GitHub release feed adapter."""

from __future__ import annotations

import json

import pytest

from text_transformer.infrastructure import github_release_feed
from text_transformer.infrastructure.github_release_feed import (
    API_URL,
    RELEASES_PAGE,
    USER_AGENT,
    GitHubReleaseFeed,
    ReleaseFeedError,
    parse_release_payload,
)

PAYLOAD = {
    "tag_name": "v1.2.0",
    "html_url": "https://github.com/example/releases/tag/v1.2.0",
    "assets": [
        {
            "name": "TextTransformer-1.2.0-linux-amd64.deb",
            "browser_download_url": "https://example.test/linux.deb",
        },
        {
            "name": "insecure",
            "browser_download_url": "http://example.test/insecure",
        },
        {"name": "no-url"},
        "not-an-asset",
    ],
}


class FakeResponse:
    def __init__(self, body: bytes) -> None:
        self._body = body

    def read(self, amount: int = -1) -> bytes:
        return self._body

    def __enter__(self) -> FakeResponse:
        return self

    def __exit__(self, *exc_info: object) -> bool:
        return False


class TestParseReleasePayload:
    def test_valid_payload(self) -> None:
        release = parse_release_payload(PAYLOAD)
        assert release.tag == "v1.2.0"
        assert release.page_url == "https://github.com/example/releases/tag/v1.2.0"
        assert [asset.name for asset in release.assets] == [
            "TextTransformer-1.2.0-linux-amd64.deb"
        ]
        assert release.assets[0].url == "https://example.test/linux.deb"

    def test_strips_tag(self) -> None:
        release = parse_release_payload({"tag_name": " v1.0 "})
        assert release.tag == "v1.0"

    def test_missing_tag_raises(self) -> None:
        with pytest.raises(ReleaseFeedError):
            parse_release_payload({"html_url": "https://example.test"})

    def test_blank_tag_raises(self) -> None:
        with pytest.raises(ReleaseFeedError):
            parse_release_payload({"tag_name": "   "})

    def test_non_object_payload_raises(self) -> None:
        with pytest.raises(ReleaseFeedError):
            parse_release_payload(["not", "an", "object"])

    def test_non_https_page_falls_back(self) -> None:
        release = parse_release_payload(
            {"tag_name": "v1", "html_url": "http://example.test"}
        )
        assert release.page_url == RELEASES_PAGE

    def test_assets_not_a_list(self) -> None:
        release = parse_release_payload({"tag_name": "v1", "assets": "nope"})
        assert release.assets == ()

    def test_missing_assets(self) -> None:
        assert parse_release_payload({"tag_name": "v1"}).assets == ()


class TestGitHubReleaseFeed:
    def test_fetches_and_parses(self) -> None:
        calls: dict[str, object] = {}

        def opener(request, timeout=None):
            calls["request"] = request
            calls["timeout"] = timeout
            return FakeResponse(json.dumps(PAYLOAD).encode("utf-8"))

        feed = GitHubReleaseFeed(opener=opener, timeout=3.0)
        release = feed.latest_release()

        assert release.tag == "v1.2.0"
        assert calls["timeout"] == 3.0
        request = calls["request"]
        assert request.full_url == API_URL
        assert request.get_header("User-agent") == USER_AGENT

    def test_default_constants(self) -> None:
        assert API_URL.endswith("/releases/latest")
        assert "PavlenkoEvgeniy/python-text-transformer" in API_URL
        assert API_URL.startswith("https://")

    def test_invalid_json_raises(self) -> None:
        feed = GitHubReleaseFeed(
            opener=lambda request, timeout=None: FakeResponse(b"not json")
        )
        with pytest.raises(ReleaseFeedError):
            feed.latest_release()

    def test_invalid_utf8_raises(self) -> None:
        feed = GitHubReleaseFeed(
            opener=lambda request, timeout=None: FakeResponse(b"\xff\xfe")
        )
        with pytest.raises(ReleaseFeedError):
            feed.latest_release()

    def test_default_opener_is_urllib(self) -> None:
        feed = GitHubReleaseFeed()
        assert feed._opener is github_release_feed.urllib.request.urlopen
