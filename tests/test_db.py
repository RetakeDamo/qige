"""Tests for P0.2 SQLite setup, migrations, writer, and repositories."""

from __future__ import annotations

import sqlite3
import tempfile
import threading
import unittest
from pathlib import Path
from unittest.mock import patch

from qige.core.contracts import GridRect, LayoutItem
from qige.data import db
from qige.data.db import DBWriter, SCHEMA_VERSION, connect, migrate
from qige.data.repositories import (
    BoxRepository,
    ItemRepository,
    LayoutRepository,
    UndoRepository,
)


class DatabaseTests(unittest.TestCase):
    def test_connect_configures_wal_timeout_foreign_keys_and_row_factory(self) -> None:
        with tempfile.TemporaryDirectory() as temp_dir:
            db_path = Path(temp_dir) / "nested" / "qige.db"
            conn = connect(db_path)
            try:
                self.assertIs(conn.row_factory, sqlite3.Row)
                self.assertEqual(conn.execute("PRAGMA journal_mode").fetchone()[0], "wal")
                self.assertGreater(conn.execute("PRAGMA busy_timeout").fetchone()[0], 0)
                self.assertEqual(conn.execute("PRAGMA foreign_keys").fetchone()[0], 1)
                self.assertTrue(db_path.is_file())
            finally:
                conn.close()

    def test_migrate_creates_p0_tables_and_is_idempotent(self) -> None:
        with tempfile.TemporaryDirectory() as temp_dir:
            conn = connect(Path(temp_dir) / "qige.db")
            try:
                self.assertEqual(migrate(conn), SCHEMA_VERSION)
                self.assertEqual(migrate(conn), SCHEMA_VERSION)
                tables = {
                    row["name"]
                    for row in conn.execute(
                        "SELECT name FROM sqlite_master WHERE type = 'table'"
                    )
                }
                self.assertTrue(
                    {"boxes", "items", "layouts", "layout_widgets", "undo_log"} <= tables
                )
                self.assertEqual(conn.execute("PRAGMA user_version").fetchone()[0], SCHEMA_VERSION)
            finally:
                conn.close()

    def test_migrate_rejects_newer_database_without_modifying_it(self) -> None:
        with tempfile.TemporaryDirectory() as temp_dir:
            conn = connect(Path(temp_dir) / "qige.db")
            try:
                conn.execute("PRAGMA user_version = 2")
                conn.commit()

                with self.assertRaisesRegex(RuntimeError, "newer than supported"):
                    migrate(conn)

                tables = conn.execute(
                    "SELECT COUNT(*) FROM sqlite_master WHERE type = 'table'"
                ).fetchone()[0]
                self.assertEqual(tables, 0)
            finally:
                conn.close()

    def test_migrate_leaves_completed_version_when_next_migration_is_missing(self) -> None:
        with tempfile.TemporaryDirectory() as temp_dir:
            conn = connect(Path(temp_dir) / "qige.db")
            try:
                with patch.object(db, "SCHEMA_VERSION", 2):
                    with self.assertRaisesRegex(RuntimeError, "no migration is defined"):
                        migrate(conn)

                self.assertEqual(conn.execute("PRAGMA user_version").fetchone()[0], 1)
                self.assertTrue(
                    conn.execute(
                        "SELECT 1 FROM sqlite_master WHERE type = 'table' AND name = 'boxes'"
                    ).fetchone()
                )
            finally:
                conn.close()

    def test_db_writer_serializes_work_and_rolls_back_failures(self) -> None:
        with tempfile.TemporaryDirectory() as temp_dir:
            db_path = Path(temp_dir) / "qige.db"
            writer = DBWriter(db_path)
            caller_thread = threading.get_ident()
            worker_threads: list[int] = []

            def create_box(conn: sqlite3.Connection, name: str) -> int:
                worker_threads.append(threading.get_ident())
                return BoxRepository(conn).create(name, f"{name}/")

            def fail_after_insert(conn: sqlite3.Connection) -> None:
                BoxRepository(conn).create("rolled back", "rolled-back/")
                raise ValueError("force transaction rollback")

            try:
                first = writer.submit(create_box, "Work")
                second = writer.submit(create_box, "Materials")
                self.assertEqual(first.result(timeout=5), 1)
                self.assertEqual(second.result(timeout=5), 2)
                self.assertEqual(len(set(worker_threads)), 1)
                self.assertNotEqual(worker_threads[0], caller_thread)

                with self.assertRaisesRegex(ValueError, "force transaction rollback"):
                    writer.submit(fail_after_insert).result(timeout=5)

                self.assertEqual(writer.submit(create_box, "Documents").result(timeout=5), 3)
            finally:
                writer.close()

            with self.assertRaisesRegex(RuntimeError, "DBWriter is closed"):
                writer.submit(create_box, "Closed")

            conn = connect(db_path)
            try:
                names = [row["name"] for row in BoxRepository(conn).list_all()]
                self.assertEqual(names, ["Documents", "Materials", "Work"])
            finally:
                conn.close()


class RepositoryTests(unittest.TestCase):
    def setUp(self) -> None:
        self.temp_dir = tempfile.TemporaryDirectory()
        self.conn = connect(Path(self.temp_dir.name) / "qige.db")
        migrate(self.conn)

    def tearDown(self) -> None:
        self.conn.close()
        self.temp_dir.cleanup()

    def test_box_and_item_crud(self) -> None:
        boxes = BoxRepository(self.conn)
        items = ItemRepository(self.conn)
        box_id = boxes.create("工作", "工作")
        item_id = items.add(box_id, "C:\\files\\brief.txt", "file")
        self.conn.commit()

        self.assertEqual(boxes.list_all()[0]["name"], "工作")
        self.assertEqual(items.list_recent(box_id)[0]["id"], item_id)
        with self.assertRaises(ValueError):
            items.list_recent(limit=0)

        items.remove(item_id)
        self.conn.commit()
        self.assertEqual(items.list_recent(box_id), [])

    def test_layout_save_load_and_failed_save_rollback(self) -> None:
        repository = LayoutRepository(self.conn)
        original = [
            LayoutItem(
                "work_box",
                GridRect(col=1, row=1, col_span=5, row_span=16),
                z_index=0,
                config={"title": "工作"},
            )
        ]
        repository.save("default", original)
        self.assertEqual(repository.load("default"), original)

        invalid = [
            original[0],
            LayoutItem("work_box", GridRect(col=2, row=1), z_index=1),
        ]
        with self.assertRaises(sqlite3.IntegrityError):
            repository.save("default", invalid)

        self.assertEqual(repository.load("default"), original)

    def test_undo_repository_pops_latest_record_atomically(self) -> None:
        repository = UndoRepository(self.conn)
        first_id = repository.push("move", {"path": "before"}, {"path": "after"})
        second_id = repository.push("layout", {"x": 1}, {"x": 2})

        popped = repository.pop_last()
        self.assertIsNotNone(popped)
        self.assertEqual(popped["id"], second_id)
        self.assertEqual(popped["before"], {"x": 1})
        self.assertEqual(repository.pop_last()["id"], first_id)
        self.assertIsNone(repository.pop_last())


if __name__ == "__main__":
    unittest.main()
