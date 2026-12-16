"""Open a URL in the operating system's default browser."""

from __future__ import annotations

import webbrowser


def open_url(url: str) -> bool:
    """Open ``url`` when it uses HTTPS.

    Raises:
        ValueError: when the URL is not an HTTPS URL.
    """
    if not isinstance(url, str) or not url.startswith("https://"):
        raise ValueError("only https URLs can be opened")
    return webbrowser.open(url)
