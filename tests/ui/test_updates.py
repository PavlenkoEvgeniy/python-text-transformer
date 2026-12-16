"""Tests for the update controller's threading and delivery."""

from __future__ import annotations

import time
from typing import Callable

from text_transformer.application.check_for_updates import CheckForUpdates
from text_transformer.domain.release import PlatformTarget, Release, UpdateInfo
from text_transformer.domain.version import Version
from text_transformer.ui.updates import STARTUP_DELAY_MS, UpdateController


class FakeRoot:
    """Collects ``after`` callbacks so tests can run the Tk event loop manually."""

    def __init__(self) -> None:
        self.callbacks: list[tuple[int, Callable[[], None]]] = []

    def after(self, delay: int, callback: Callable[[], None]) -> str:
        self.callbacks.append((delay, callback))
        return f"after-{len(self.callbacks)}"

    def run_until(self, condition: Callable[[], bool], limit: int = 3000) -> bool:
        for _ in range(limit):
            if condition():
                return True
            if self.callbacks:
                _, callback = self.callbacks.pop(0)
                callback()
            else:
                time.sleep(0.001)
        return condition()


class FakeCheck:
    def __init__(self, info: UpdateInfo | None = None, error: Exception | None = None) -> None:
        self.info = info
        self.error = error
        self.calls: list[tuple[PlatformTarget, str | None]] = []

    def execute(
        self, target: PlatformTarget, linux_package_kind: str | None = None
    ) -> UpdateInfo | None:
        self.calls.append((target, linux_package_kind))
        if self.error is not None:
            raise self.error
        return self.info


INFO = UpdateInfo(
    version=Version((1, 2, 0)),
    download_url="https://example.test/setup.exe",
    release_url="https://example.test/release",
)


def make_controller(check, **kwargs):
    updates: list[UpdateInfo] = []
    errors: list[str] = []
    latest: list[bool] = []
    root = FakeRoot()
    controller = UpdateController(
        root=root,
        check=check,
        target=PlatformTarget.WINDOWS,
        package_kind=None,
        on_update=updates.append,
        on_error=errors.append,
        on_latest=lambda: latest.append(True),
        **kwargs,
    )
    return controller, root, updates, errors, latest


def wait_for_thread(controller: UpdateController) -> None:
    assert controller._thread is not None
    controller._thread.join(timeout=2.0)
    assert not controller._thread.is_alive()


class TestUpdateController:
    def test_successful_check_reports_update(self) -> None:
        check = FakeCheck(info=INFO)
        controller, root, updates, errors, latest = make_controller(check)

        controller.check(manual=True)
        wait_for_thread(controller)
        assert root.run_until(lambda: bool(updates))

        assert updates == [INFO]
        assert errors == []
        assert latest == []
        assert check.calls == [(PlatformTarget.WINDOWS, None)]

    def test_automatic_no_update_is_silent(self) -> None:
        check = FakeCheck(info=None)
        controller, root, updates, errors, latest = make_controller(check)

        controller.check(manual=False)
        wait_for_thread(controller)
        root.run_until(lambda: False, limit=200)

        assert updates == []
        assert errors == []
        assert latest == []

    def test_manual_no_update_reports_latest(self) -> None:
        check = FakeCheck(info=None)
        controller, root, updates, errors, latest = make_controller(check)

        controller.check(manual=True)
        wait_for_thread(controller)
        assert root.run_until(lambda: bool(latest))

        assert latest == [True]
        assert updates == []
        assert errors == []

    def test_manual_failure_is_reported(self) -> None:
        check = FakeCheck(error=OSError("offline"))
        controller, root, updates, errors, latest = make_controller(check)

        controller.check(manual=True)
        wait_for_thread(controller)
        assert root.run_until(lambda: bool(errors))

        assert errors == ["offline"]
        assert updates == []
        assert latest == []

    def test_automatic_failure_is_silent(self) -> None:
        check = FakeCheck(error=OSError("offline"))
        controller, root, updates, errors, latest = make_controller(check)

        controller.check(manual=False)
        wait_for_thread(controller)
        root.run_until(lambda: False, limit=200)

        assert errors == []
        assert updates == []

    def test_error_without_message_uses_type_name(self) -> None:
        check = FakeCheck(error=OSError())
        controller, root, updates, errors, latest = make_controller(check)

        controller.check(manual=True)
        wait_for_thread(controller)
        assert root.run_until(lambda: bool(errors))
        assert errors == ["OSError"]

    def test_automatic_check_is_scheduled_after_delay(self) -> None:
        check = FakeCheck(info=INFO)
        controller, root, updates, errors, latest = make_controller(check)

        controller.schedule_automatic()

        assert root.callbacks[0][0] == STARTUP_DELAY_MS
        assert root.run_until(lambda: bool(updates))
        assert updates == [INFO]

    def test_linux_package_kind_is_forwarded(self) -> None:
        check = FakeCheck(info=None)
        root = FakeRoot()
        controller = UpdateController(
            root=root,
            check=check,
            target=PlatformTarget.LINUX,
            package_kind="rpm",
            on_update=lambda info: None,
            on_error=lambda message: None,
        )

        controller.check(manual=False)
        wait_for_thread(controller)
        root.run_until(lambda: False, limit=200)

        assert check.calls == [(PlatformTarget.LINUX, "rpm")]

    def test_second_check_while_running_marks_manual_pending(self) -> None:
        check = FakeCheck(info=None)
        controller, root, updates, errors, latest = make_controller(check)
        controller._running = True

        controller.check(manual=True)

        assert controller._manual_pending is True
        assert check.calls == []

    def test_check_use_case_is_accepted_as_port(self) -> None:
        from tests.conftest import FakeReleaseFeed

        release = Release(tag="v1.0.0", page_url="https://example.test")
        check = CheckForUpdates(FakeReleaseFeed(release), Version((1, 0, 0)))
        controller, root, updates, errors, latest = make_controller(check)

        controller.check(manual=True)
        wait_for_thread(controller)
        assert root.run_until(lambda: bool(latest))

        assert updates == []
        assert errors == []
