"""提醒与重复规则：定时器 + 启动补提醒。

schedule 用 RFC 5545 子集（FREQ / INTERVAL / BYDAY / BYMONTHDAY），
实现时直接解析字符串，不引 dateutil，避免多一个依赖。
启动时对错过的提醒只做一次补偿（合并成一条），不要连环弹。
"""

from __future__ import annotations


class ReminderService:
    def schedule(self, entry_id: int, rule: str) -> None:
        """写库 + 注册 QTimer；同一 entry 重复注册要先撤旧的。"""
        raise NotImplementedError("ReminderService.schedule")

    def cancel(self, entry_id: int) -> None:
        raise NotImplementedError("ReminderService.cancel")

    def next_fire(self, rule: str, after: str) -> str:
        """返回下一次触发时间（ISO 字符串）。纯函数，便于单测。"""
        raise NotImplementedError("ReminderService.next_fire")

    def catch_up(self) -> int:
        """启动补偿：把错过的提醒合并成一条，返回条数。"""
        raise NotImplementedError("ReminderService.catch_up")
