"""Run update checks away from the UI thread and deliver the result on it."""

from __future__ import annotations

import queue
import threading
import tkinter as tk
from collections.abc import Callable
from dataclasses import dataclass

from ..application.check_for_updates import CheckForUpdates
from ..domain.release import PlatformTarget, UpdateInfo

STARTUP_DELAY_MS = 1500
POLL_INTERVAL_MS = 100


@dataclass(frozen=True, slots=True)
class UpdateEvent:
    """One finished check, as handed from the worker to the UI thread."""

    manual: bool
    info: UpdateInfo | None = None
    error: str | None = None


class UpdateController:
    """Own the update-check worker thread and the Tk-side delivery.

    The worker never touches widgets: it only puts an :class:`UpdateEvent` on a
    queue. A ``root.after`` poll drains the queue on the UI thread.
    """

    def __init__(
        self,
        *,
        root: tk.Misc,
        check: CheckForUpdates,
        target: PlatformTarget,
        package_kind: str | None,
        on_update: Callable[[UpdateInfo], None],
        on_error: Callable[[str], None],
        on_latest: Callable[[], None] | None = None,
        startup_delay_ms: int = STARTUP_DELAY_MS,
        poll_interval_ms: int = POLL_INTERVAL_MS,
    ) -> None:
        self._root = root
        self._check = check
        self._target = target
        self._package_kind = package_kind
        self._on_update = on_update
        self._on_error = on_error
        self._on_latest = on_latest
        self._startup_delay_ms = startup_delay_ms
        self._poll_interval_ms = poll_interval_ms

        self._queue: queue.Queue[UpdateEvent] = queue.Queue()
        self._thread: threading.Thread | None = None
        self._running = False
        self._poll_scheduled = False
        self._manual_pending = False

    def schedule_automatic(self) -> None:
        """Ask for an automatic check after the startup delay."""
        self._root.after(self._startup_delay_ms, self._automatic_check)

    def check(self, manual: bool = False) -> None:
        """Start a check, or remember a manual request while one is running."""
        if self._running:
            self._manual_pending = self._manual_pending or manual
            return
        self._start(manual)

    def _automatic_check(self) -> None:
        self.check(manual=False)

    def _start(self, manual: bool) -> None:
        self._running = True
        self._thread = threading.Thread(
            target=self._work, args=(manual,), daemon=True
        )
        self._thread.start()
        self._schedule_poll()

    def _work(self, manual: bool) -> None:
        try:
            info = self._check.execute(self._target, self._package_kind)
        except Exception as error:  # noqa: BLE001 - a check must never crash the app
            self._queue.put(UpdateEvent(manual=manual, error=str(error) or type(error).__name__))
        else:
            self._queue.put(UpdateEvent(manual=manual, info=info))

    def _schedule_poll(self) -> None:
        if not self._poll_scheduled:
            self._poll_scheduled = True
            self._root.after(self._poll_interval_ms, self._poll)

    def _poll(self) -> None:
        self._poll_scheduled = False
        while True:
            try:
                event = self._queue.get_nowait()
            except queue.Empty:
                break
            self._running = False
            self._handle(event)

        if self._manual_pending:
            self._manual_pending = False
            self._start(manual=True)
        elif self._running:
            self._schedule_poll()

    def _handle(self, event: UpdateEvent) -> None:
        if event.error is not None:
            if event.manual:
                self._on_error(event.error)
            return
        if event.info is not None:
            self._on_update(event.info)
        elif event.manual and self._on_latest is not None:
            self._on_latest()
