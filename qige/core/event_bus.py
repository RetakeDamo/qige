"""强类型事件总线：主题 → 订阅者。用于“数据变了，谁关心谁重绘”。

约束（v3 第 05 页）：
- 只按 EventTopic 广播，不接受裸字符串；
- 同一主题的订阅者按注册顺序同步调用，回调里不要做 IO；
- worker 线程发出的事件必须经 Qt 信号切回 UI 线程，见 workers.post_to_ui。
"""

from __future__ import annotations

from collections.abc import Callable
from typing import Any

from qige.core.contracts import EventTopic


Handler = Callable[[EventTopic, dict[str, Any]], None]


class EventBus:
    """订阅 / 退订 / 广播。骨架阶段不实现线程安全细节。"""

    def __init__(self) -> None:
        self._handlers: dict[EventTopic, list[Handler]] = {}

    def subscribe(self, topic: EventTopic, handler: Handler) -> Callable[[], None]:
        """返回退订函数。组件 dispose() 时必须调它，否则会内存泄漏。"""
        raise NotImplementedError("EventBus.subscribe")

    def publish(self, topic: EventTopic, payload: dict[str, Any] | None = None) -> None:
        """同步广播；单个 handler 抛异常不影响其余 handler，但要记日志。"""
        raise NotImplementedError("EventBus.publish")

    def clear(self) -> None:
        """应用退出、或组件热重载时清空。"""
        raise NotImplementedError("EventBus.clear")


bus = EventBus()
