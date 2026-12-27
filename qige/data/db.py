"""SQLite 连接与迁移。

启动时先建连接读快照再刷新索引，界面才能秒开（v3 第 10 页）。
必须开：journal_mode=WAL、busy_timeout、foreign_keys=ON。
写操作统一走单写者（DBWriter），避免多线程争锁。
"""

from __future__ import annotations

import sqlite3
from concurrent.futures import Future, ThreadPoolExecutor
from pathlib import Path
from threading import Lock
from typing import Any, Callable, TypeVar

SCHEMA_VERSION = 1
BUSY_TIMEOUT_MS = 5_000
_T = TypeVar("_T")


def connect(db_path: Path) -> sqlite3.Connection:
    """返回已设好 PRAGMA 与 row_factory 的连接；文件不存在时先建目录。"""
    db_path.parent.mkdir(parents=True, exist_ok=True)
    conn = sqlite3.connect(db_path, timeout=BUSY_TIMEOUT_MS / 1000)
    conn.row_factory = sqlite3.Row
    try:
        apply_pragmas(conn)
    except BaseException:
        conn.close()
        raise
    return conn


def migrate(conn: sqlite3.Connection) -> int:
    """按 user_version 顺序跑 schema.sql 与增量迁移，返回目标版本号。"""
    if conn.in_transaction:
        raise sqlite3.ProgrammingError("migrations cannot run inside an active transaction")

    version = int(conn.execute("PRAGMA user_version").fetchone()[0])
    if version > SCHEMA_VERSION:
        raise RuntimeError(
            f"database schema version {version} is newer than supported version {SCHEMA_VERSION}"
        )

    while version < SCHEMA_VERSION:
        target_version = version + 1
        migration_path = (
            Path(__file__).with_name("schema.sql")
            if target_version == 1
            else Path(__file__).with_name(f"migration_{target_version:04d}.sql")
        )
        if not migration_path.is_file():
            raise RuntimeError(f"no migration is defined for schema version {target_version}")

        schema = migration_path.read_text(encoding="utf-8")
        script = (
            "BEGIN IMMEDIATE;\n"
            f"{schema}\n"
            f"PRAGMA user_version = {target_version};\n"
            "COMMIT;"
        )
        try:
            conn.executescript(script)
        except BaseException:
            if conn.in_transaction:
                conn.rollback()
            raise
        version = target_version

    return version


def apply_pragmas(conn: sqlite3.Connection) -> None:
    journal_mode = conn.execute("PRAGMA journal_mode = WAL").fetchone()[0]
    if str(journal_mode).lower() != "wal":
        raise sqlite3.OperationalError(f"SQLite did not enable WAL mode: {journal_mode}")
    conn.execute(f"PRAGMA busy_timeout = {BUSY_TIMEOUT_MS}")
    conn.execute("PRAGMA foreign_keys = ON")


class DBWriter:
    """单写者：所有写事务排队执行，读走独立连接（WAL 允许读写并行）。"""

    def __init__(self, db_path: Path) -> None:
        self.db_path = db_path
        self._executor = ThreadPoolExecutor(max_workers=1, thread_name_prefix="qige-db-writer")
        self._lock = Lock()
        self._closed = False
        self._connection: sqlite3.Connection | None = None

    def submit(
        self,
        fn: Callable[..., _T],
        *args: Any,
        **kwargs: Any,
    ) -> Future[_T]:
        """排队执行 fn(conn, *args)；调用方从 Future 获取结果或写入异常。"""
        with self._lock:
            if self._closed:
                raise RuntimeError("DBWriter is closed")
            return self._executor.submit(self._run_transaction, fn, args, kwargs)

    def _run_transaction(
        self,
        fn: Callable[..., _T],
        args: tuple[Any, ...],
        kwargs: dict[str, Any],
    ) -> _T:
        conn = self._get_connection()
        conn.execute("BEGIN IMMEDIATE")
        try:
            result = fn(conn, *args, **kwargs)
            conn.commit()
            return result
        except BaseException:
            if conn.in_transaction:
                conn.rollback()
            raise

    def _get_connection(self) -> sqlite3.Connection:
        if self._connection is None:
            conn = connect(self.db_path)
            try:
                migrate(conn)
            except BaseException:
                conn.close()
                raise
            self._connection = conn
        return self._connection

    def _close_connection(self) -> None:
        if self._connection is not None:
            self._connection.close()
            self._connection = None

    def close(self) -> None:
        """停止接收任务，排空队列并在线程内关闭写连接。"""
        with self._lock:
            if self._closed:
                return
            self._closed = True
            close_future = self._executor.submit(self._close_connection)

        self._executor.shutdown(wait=True)
        close_future.result()
