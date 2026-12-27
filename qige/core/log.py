"""loguru 统一装配。

v3 第 10 页的“可观测性”：结构化记录模块、耗时、结果与重试次数；
图标/缩略图之类只写哈希摘要，日志里不出现完整文件名，避免泄露目录结构。
"""

from __future__ import annotations

import sys
from functools import wraps
from time import perf_counter
from typing import Any, Callable, ParamSpec, TypeVar

from loguru import logger

from qige.core.paths import app_paths

_CONFIGURED = False
_P = ParamSpec("_P")
_R = TypeVar("_R")


def setup(level: str = "INFO", rotate_mb: int = 5, retention_days: int = 14) -> None:
    """注册 stderr + 滚动文件 sink（logs/qige_{time}.log）。重复调用只生效一次。"""
    global _CONFIGURED
    if _CONFIGURED:
        return
    if rotate_mb <= 0:
        raise ValueError("rotate_mb must be greater than zero")
    if retention_days <= 0:
        raise ValueError("retention_days must be greater than zero")

    log_dir = app_paths().logs
    log_dir.mkdir(parents=True, exist_ok=True)

    logger.configure(extra={"module": "qige"})
    logger.add(
        str(log_dir / "qige_{time:YYYY-MM-DD}.log"),
        level=level,
        format="{time:YYYY-MM-DD HH:mm:ss.SSS} | {level:<8} | {extra[module]} | {message}",
        rotation=f"{rotate_mb} MB",
        retention=f"{retention_days} days",
        encoding="utf-8",
        enqueue=True,
        backtrace=False,
        diagnose=False,
    )
    logger.add(
        sys.stderr,
        level=level,
        format="{time:YYYY-MM-DD HH:mm:ss.SSS} | {level:<8} | {extra[module]} | {message}",
        backtrace=False,
        diagnose=False,
    )
    logger.remove(0)
    _CONFIGURED = True


def get_logger(module: str) -> Any:
    """取带 module 绑定的 logger：logger = get_logger("organizer")。"""
    if not module:
        raise ValueError("module must not be empty")
    return logger.bind(module=module)


def timed(module: str, action: str) -> Callable[[Callable[_P, _R]], Callable[_P, _R]]:
    """装饰器：记录 action 的耗时与成败，供 worker 与 service 统一埋点。"""
    log = get_logger(module)

    def decorator(fn: Callable[_P, _R]) -> Callable[_P, _R]:
        @wraps(fn)
        def wrapper(*args: _P.args, **kwargs: _P.kwargs) -> _R:
            started = perf_counter()
            try:
                result = fn(*args, **kwargs)
            except Exception as exc:
                duration_ms = (perf_counter() - started) * 1000
                log.error(
                    "operation.failed action={} duration_ms={:.2f} error_type={}",
                    action,
                    duration_ms,
                    type(exc).__name__,
                )
                raise

            duration_ms = (perf_counter() - started) * 1000
            log.info("operation.completed action={} duration_ms={:.2f}", action, duration_ms)
            return result

        return wrapper

    return decorator
