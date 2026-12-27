"""今日节奏组件私有逻辑：只做本组件的编排，落库仍走 L3 journal_service。

放在组件目录里是为了让“组件自带逻辑”成立：删掉组件目录不应影响其他模块。
"""

from __future__ import annotations

from typing import Any


class TodayRhythmService:
    def __init__(self, journal) -> None:  # type: ignore[no-untyped-def]
        self.journal = journal

    def list_today(self) -> list[dict[str, Any]]:
        """按时间顺序聚合：日程 → 打卡 → 随手记。"""
        raise NotImplementedError("TodayRhythmService.list_today")

    def create_quick(self, text: str) -> int:
        """Ctrl+N 快速记录：一句话直接落成 journal，不加字段。"""
        raise NotImplementedError("TodayRhythmService.create_quick")

    def toggle_checkin(self, habit_id: int) -> None:
        """打卡 / 取消：写 habit_logs，同步刷新连续天数与周打卡点。"""
        raise NotImplementedError("TodayRhythmService.toggle_checkin")
