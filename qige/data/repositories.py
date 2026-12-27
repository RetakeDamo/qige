"""仓储：一张核心表一个类。只做 CRUD 与查询，不含业务判断。

在 service 看来这是唯一的数据入口；换存储实现（比如未来换 DuckDB）只改这里。
"""

from __future__ import annotations

from typing import Any

from qige.core.contracts import Entry, LayoutItem


class _Repo:
    def __init__(self, conn) -> None:  # type: ignore[no-untyped-def]
        self.conn = conn


class BoxRepository(_Repo):
    def list_all(self) -> list[dict[str, Any]]:
        raise NotImplementedError("BoxRepository.list_all")

    def create(self, name: str, directory: str) -> int:
        raise NotImplementedError("BoxRepository.create")


class ItemRepository(_Repo):
    def add(self, box_id: int, path: str, kind: str) -> int:
        raise NotImplementedError("ItemRepository.add")

    def list_recent(self, box_id: int | None = None, limit: int = 6) -> list[dict]:
        raise NotImplementedError("ItemRepository.list_recent")

    def remove(self, item_id: int) -> None:
        raise NotImplementedError("ItemRepository.remove")


class EntryRepository(_Repo):
    """entries + habits + habit_logs 的唯一读写点（JournalService 只调它）。"""

    def list_by_date(self, entry_date: str) -> list[Entry]:
        raise NotImplementedError("EntryRepository.list_by_date")

    def upsert(self, entry: Entry) -> int:
        raise NotImplementedError("EntryRepository.upsert")

    def soft_delete(self, entry_id: int) -> None:
        raise NotImplementedError("EntryRepository.soft_delete")


class LayoutRepository(_Repo):
    """实现 core.contracts.LayoutStore 协议：load / save 单事务。"""

    def load(self, name: str) -> list[LayoutItem]:
        raise NotImplementedError("LayoutRepository.load")

    def save(self, name: str, items: list[LayoutItem]) -> None:
        raise NotImplementedError("LayoutRepository.save")


class UndoRepository(_Repo):
    def push(self, op: str, before: dict, after: dict) -> int:
        raise NotImplementedError("UndoRepository.push")

    def pop_last(self) -> dict | None:
        raise NotImplementedError("UndoRepository.pop_last")
