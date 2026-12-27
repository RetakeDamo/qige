"""watchdog 封装：目录变化 → 去抖后的事件。

要点（v3 第 04 / 10 页）：
- 监听线程里只投递，不做解析、不动文件；
- 过滤自身产生的写入（收纳过程中的 move / copy），否则会自激；
- 一次拖入多个文件时合并成一批，避免逐条触发。
"""

from __future__ import annotations

from pathlib import Path
from typing import Any, Callable

from qige.core.contracts import FileWatcher


class WatchdogFileWatcher(FileWatcher):
    def __init__(self, debounce_ms: int = 400) -> None:
        self.debounce_ms = debounce_ms

    def start(self, roots: list[Path], on_change: Callable[[Any], None]) -> None:
        """递归监听 roots；on_change 收到批量事件列表。"""
        raise NotImplementedError("WatchdogFileWatcher.start")

    def stop(self) -> None:
        """停 observer 并 join，退出时不能卡住。"""
        raise NotImplementedError("WatchdogFileWatcher.stop")

    def ignore(self, paths: list[Path]) -> None:
        """登记“自己正在写”的路径，短时内忽略其事件。"""
        raise NotImplementedError("WatchdogFileWatcher.ignore")
