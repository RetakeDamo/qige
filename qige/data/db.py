"""SQLite 连接与迁移。

启动时先建连接读快照再刷新索引，界面才能秒开（v3 第 10 页）。
必须开：journal_mode=WAL、busy_timeout、foreign_keys=ON。
写操作统一走单写者（DBWriter），避免多线程争锁。
"""

from __future__ import annotations

import sqlite3
from pathlib import Path

SCHEMA_VERSION = 1


def connect(db_path: Path) -> sqlite3.Connection:
    """返回已设好 PRAGMA 与 row_factory 的连接；文件不存在时先建目录。"""
    raise NotImplementedError("db.connect")


def migrate(conn: sqlite3.Connection) -> int:
    """按 user_version 顺序跑 schema.sql 与增量迁移，返回目标版本号。"""
    raise NotImplementedError("db.migrate")


def apply_pragmas(conn: sqlite3.Connection) -> None:
    raise NotImplementedError("db.apply_pragmas")


class DBWriter:
    """单写者：所有写事务排队执行，读走独立连接（WAL 允许读写并行）。"""

    def __init__(self, db_path: Path) -> None:
        self.db_path = db_path

    def submit(self, fn, *args, **kwargs):  # type: ignore[no-untyped-def]
        """在写线程里执行 fn(conn, *args)，单事务提交，失败回滚并抛领域异常。"""
        raise NotImplementedError("DBWriter.submit")

    def close(self) -> None:
        raise NotImplementedError("DBWriter.close")
