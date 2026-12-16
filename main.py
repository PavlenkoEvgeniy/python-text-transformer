"""Entry point for running the application from a source checkout.

``python main.py`` works without installing the package: the ``src`` directory
is added to ``sys.path`` unless the application is running as a frozen build.
"""

import sys
from pathlib import Path

if not getattr(sys, "frozen", False):
    sys.path.insert(0, str(Path(__file__).resolve().parent / "src"))

from text_transformer.ui.app import main  # noqa: E402

if __name__ == "__main__":
    main()
