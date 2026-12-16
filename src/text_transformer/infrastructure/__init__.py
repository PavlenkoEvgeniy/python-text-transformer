"""Adapters for the network, the filesystem, and the operating system."""

from .browser import open_url
from .github_release_feed import (
    API_URL,
    RELEASES_PAGE,
    REPOSITORY,
    GitHubReleaseFeed,
    ReleaseFeedError,
    parse_release_payload,
)
from .platform_info import current_target, linux_package_kind, package_kind_for_target
from .settings_store import Settings, SettingsStore, default_settings_path

__all__ = [
    "API_URL",
    "RELEASES_PAGE",
    "REPOSITORY",
    "GitHubReleaseFeed",
    "ReleaseFeedError",
    "Settings",
    "SettingsStore",
    "current_target",
    "default_settings_path",
    "linux_package_kind",
    "open_url",
    "package_kind_for_target",
    "parse_release_payload",
]
