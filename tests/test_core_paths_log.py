"""Tests for P0.1 application paths and logging."""

from __future__ import annotations

import sys
import tempfile
import unittest
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import patch

from loguru import logger

from qige.core import log
from qige.core.paths import AppPaths, LibraryPaths, resources_dir


class PathsTests(unittest.TestCase):
    def test_app_paths_ensure_creates_private_directories_only(self) -> None:
        with tempfile.TemporaryDirectory() as temp_dir:
            paths = AppPaths(Path(temp_dir) / "Qige")

            paths.ensure()

            self.assertEqual(
                {path.name for path in paths.root.iterdir()},
                {"icons", "thumbs", "logs", "plugins"},
            )
            self.assertFalse(paths.db.exists())
            self.assertFalse(paths.settings.exists())

    def test_library_paths_ensure_creates_root_and_inbox(self) -> None:
        with tempfile.TemporaryDirectory() as temp_dir:
            paths = LibraryPaths(Path(temp_dir) / "QigeLibrary")

            paths.ensure()

            self.assertTrue(paths.root.is_dir())
            self.assertTrue(paths.inbox.is_dir())
            self.assertEqual(list(paths.root.iterdir()), [paths.inbox])

    def test_resources_dir_points_to_package_resources_in_source_tree(self) -> None:
        expected = Path(__file__).resolve().parents[1] / "qige" / "resources"
        self.assertEqual(resources_dir(), expected)

    def test_resources_dir_finds_pyinstaller_package_resources(self) -> None:
        with tempfile.TemporaryDirectory() as temp_dir:
            packaged_resources = Path(temp_dir) / "qige" / "resources"
            packaged_resources.mkdir(parents=True)

            with patch.object(sys, "_MEIPASS", temp_dir, create=True):
                self.assertEqual(resources_dir(), packaged_resources)


class LoggingTests(unittest.TestCase):
    def test_setup_registers_utf8_file_and_stderr_sinks_once(self) -> None:
        with tempfile.TemporaryDirectory() as temp_dir:
            logs_dir = Path(temp_dir) / "logs"
            with (
                patch.object(log, "_CONFIGURED", False),
                patch.object(log, "app_paths", return_value=SimpleNamespace(logs=logs_dir)),
                patch.object(log, "logger") as mock_logger,
            ):
                log.setup(level="DEBUG", rotate_mb=3, retention_days=7)
                log.setup(level="DEBUG", rotate_mb=3, retention_days=7)

            self.assertTrue(logs_dir.is_dir())
            self.assertEqual(mock_logger.add.call_count, 2)
            file_call = mock_logger.add.call_args_list[0]
            self.assertEqual(
                file_call.args[0],
                str(logs_dir / "qige_{time:YYYY-MM-DD}.log"),
            )
            self.assertEqual(file_call.kwargs["encoding"], "utf-8")
            self.assertEqual(file_call.kwargs["rotation"], "3 MB")
            self.assertEqual(file_call.kwargs["retention"], "7 days")
            mock_logger.remove.assert_called_once_with(0)

    def test_timed_logs_success_and_failure_without_exception_message(self) -> None:
        messages: list[str] = []
        sink_id = logger.add(
            messages.append,
            format="{extra[module]}|{message}",
            level="INFO",
            filter=lambda record: "module" in record["extra"],
        )
        try:
            @log.timed("test.module", "successful_action")
            def succeed(value: int) -> int:
                return value + 1

            @log.timed("test.module", "failed_action")
            def fail() -> None:
                raise ValueError("sensitive path should not be logged")

            self.assertEqual(succeed(2), 3)
            with self.assertRaisesRegex(ValueError, "sensitive path"):
                fail()
        finally:
            logger.remove(sink_id)

        self.assertTrue(any("test.module|operation.completed" in message for message in messages))
        self.assertTrue(any("action=successful_action" in message for message in messages))
        self.assertTrue(any("test.module|operation.failed" in message for message in messages))
        self.assertTrue(any("error_type=ValueError" in message for message in messages))
        self.assertFalse(any("sensitive path" in message for message in messages))


if __name__ == "__main__":
    unittest.main()
