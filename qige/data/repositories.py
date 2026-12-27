"""仓储：一张核心表一个类。只做 CRUD 与查询，不含业务判断。

在 service 看来这是唯一的数据入口；换存储实现（比如未来换 DuckDB）只改这里。
"""

from __future__ import annotations

import json
import sqlite3
from collections.abc import Iterator
from contextlib import contextmanager
from typing import Any

from qige.core.contracts import Entry, GridRect, LayoutItem


class _Repo:
    def __init__(self, conn: sqlite3.Connection) -> None:
        self.conn = conn


@contextmanager
def _transaction(conn: sqlite3.Connection) -> Iterator[None]:
    owns_transaction = not conn.in_transaction
    if owns_transaction:
        conn.execute("BEGIN IMMEDIATE")
    try:
        yield
        if owns_transaction:
            conn.commit()
    except BaseException:
        if owns_transaction and conn.in_transaction:
            conn.rollback()
        raise


def _inserted_id(cursor: sqlite3.Cursor, table: str) -> int:
    if cursor.lastrowid is None:
        raise sqlite3.DatabaseError(f"SQLite did not return an id for {table} insert")
    return cursor.lastrowid


class BoxRepository(_Repo):
    def list_all(self) -> list[dict[str, Any]]:
        rows = self.conn.execute(
            "SELECT id, name, color, directory, sort_order "
            "FROM boxes ORDER BY sort_order, name, id"
        )
        return [dict(row) for row in rows]

    def create(self, name: str, directory: str) -> int:
        cursor = self.conn.execute(
            "INSERT INTO boxes(name, directory) VALUES (?, ?)",
            (name, directory),
        )
        return _inserted_id(cursor, "boxes")


class ItemRepository(_Repo):
    def add(self, box_id: int, path: str, kind: str) -> int:
        cursor = self.conn.execute(
            "INSERT INTO items(box_id, path, kind) VALUES (?, ?, ?)",
            (box_id, path, kind),
        )
        return _inserted_id(cursor, "items")

    def list_recent(
        self,
        box_id: int | None = None,
        limit: int = 6,
    ) -> list[dict[str, Any]]:
        if limit < 1:
            raise ValueError("limit must be greater than zero")

        query = (
            "SELECT id, box_id, path, kind, pinned, opened_at, created_at "
            "FROM items "
        )
        params: tuple[Any, ...]
        if box_id is None:
            params = (limit,)
        else:
            query += "WHERE box_id = ? "
            params = (box_id, limit)
        query += "ORDER BY COALESCE(opened_at, created_at) DESC, id DESC LIMIT ?"
        return [dict(row) for row in self.conn.execute(query, params)]

    def remove(self, item_id: int) -> None:
        self.conn.execute("DELETE FROM items WHERE id = ?", (item_id,))


class EntryRepository(_Repo):
    """entries + habits + habit_logs 的唯一读写点（JournalService 只调它）。"""

    def list_by_date(self, entry_date: str) -> list[Entry]:
        # P2 adds the entries schema and repository behavior.
        raise NotImplementedError("EntryRepository.list_by_date")

    def upsert(self, entry: Entry) -> int:
        raise NotImplementedError("EntryRepository.upsert")

    def soft_delete(self, entry_id: int) -> None:
        raise NotImplementedError("EntryRepository.soft_delete")


class LayoutRepository(_Repo):
    """实现 core.contracts.LayoutStore 协议：load / save 单事务。"""

    def load(self, name: str) -> list[LayoutItem]:
        rows = self.conn.execute(
            "SELECT widget_id, col, row, col_span, row_span, z_index, config_json "
            "FROM layouts JOIN layout_widgets ON layout_widgets.layout_id = layouts.id "
            "WHERE layouts.name = ? ORDER BY z_index, widget_id",
            (name,),
        )
        items: list[LayoutItem] = []
        for row in rows:
            config = json.loads(row["config_json"])
            if not isinstance(config, dict):
                raise ValueError(f"layout config for {row['widget_id']} must be a JSON object")
            items.append(
                LayoutItem(
                    widget_id=row["widget_id"],
                    rect=GridRect(
                        col=row["col"],
                        row=row["row"],
                        col_span=row["col_span"],
                        row_span=row["row_span"],
                    ),
                    z_index=row["z_index"],
                    config=config,
                )
            )
        return items

    def save(self, name: str, items: list[LayoutItem]) -> None:
        with _transaction(self.conn):
            self.conn.execute(
                "INSERT INTO layouts(name, updated_at) VALUES (?, CURRENT_TIMESTAMP) "
                "ON CONFLICT(name) DO UPDATE SET updated_at = CURRENT_TIMESTAMP",
                (name,),
            )
            layout_id = self.conn.execute(
                "SELECT id FROM layouts WHERE name = ?",
                (name,),
            ).fetchone()["id"]
            self.conn.execute("DELETE FROM layout_widgets WHERE layout_id = ?", (layout_id,))
            self.conn.executemany(
                "INSERT INTO layout_widgets("
                "layout_id, widget_id, col, row, col_span, row_span, z_index, config_json"
                ") VALUES (?, ?, ?, ?, ?, ?, ?, ?)",
                [
                    (
                        layout_id,
                        item.widget_id,
                        item.rect.col,
                        item.rect.row,
                        item.rect.col_span,
                        item.rect.row_span,
                        item.z_index,
                        json.dumps(
                            item.config,
                            ensure_ascii=False,
                            sort_keys=True,
                            allow_nan=False,
                        ),
                    )
                    for item in items
                ],
            )


class UndoRepository(_Repo):
    def push(self, op: str, before: dict[str, Any], after: dict[str, Any]) -> int:
        with _transaction(self.conn):
            cursor = self.conn.execute(
                "INSERT INTO undo_log(op, before_json, after_json) VALUES (?, ?, ?)",
                (
                    op,
                    json.dumps(before, ensure_ascii=False, sort_keys=True, allow_nan=False),
                    json.dumps(after, ensure_ascii=False, sort_keys=True, allow_nan=False),
                ),
            )
            return _inserted_id(cursor, "undo_log")

    def pop_last(self) -> dict[str, Any] | None:
        with _transaction(self.conn):
            row = self.conn.execute(
                "SELECT id, op, before_json, after_json, created_at "
                "FROM undo_log ORDER BY id DESC LIMIT 1"
            ).fetchone()
            if row is None:
                return None

            self.conn.execute("DELETE FROM undo_log WHERE id = ?", (row["id"],))
            return {
                "id": row["id"],
                "op": row["op"],
                "before": json.loads(row["before_json"]),
                "after": json.loads(row["after_json"]),
                "created_at": row["created_at"],
            }
