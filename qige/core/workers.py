"""UI 线程不做 IO。所有重活走这里。

v3 第 10 页的边界：
- 任务入队即返回，超过一帧的工作一律后台；
- 每个任务带 request_id，结果按 request_id 丢弃过期结果；
- 有界队列：限制长度，避免一次拖入上千文件时内存翻倍；
- 可取消：收纳盒关闭 / 退出时标记取消并等待收尾。
"""

from __future__ import annotations

from collections.abc import Callable
from typing import Any


class WorkerPool:
    """QThreadPool 的薄封装。骨架阶段不 import PySide6，避免自检时就依赖 Qt。"""

    def __init__(self, max_threads: int = 4, queue_limit: int = 256) -> None:
        self.max_threads = max_threads
        self.queue_limit = queue_limit

    def submit(
        self,
        fn: Callable[..., Any],
        *args: Any,
        request_id: str | None = None,
        on_done: Callable[[Any], None] | None = None,
        on_error: Callable[[BaseException], None] | None = None,
        **kwargs: Any,
    ) -> str:
        """投递任务，返回 request_id；on_done 保证在 UI 线程执行。"""
        raise NotImplementedError("WorkerPool.submit")

    def cancel(self, request_id: str) -> bool:
        """标记取消；已在执行的任务由 fn 自己检查取消位。"""
        raise NotImplementedError("WorkerPool.cancel")

    def shutdown(self, wait_ms: int = 3000) -> None:
        """退出时收尾：不再接新任务，等队列清空或超时。"""
        raise NotImplementedError("WorkerPool.shutdown")


def post_to_ui(fn: Callable[[], None]) -> None:
    """把回调调度回 Qt 主线程（实现时用 QMetaObject.invokeMethod + QueuedConnection）。"""
    raise NotImplementedError("post_to_ui")
