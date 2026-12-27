"""日志 / 打卡 / 随手记：三种语义共用一条时间线（v3 第 07 页）。

    entries          统一时间线（event / checkin / journal）
    habits           习惯定义（title / unit / target_value / schedule）
    habit_logs       每日打卡事实（UNIQUE(habit_id, log_date) 保证一天只一次）

纪律：删除一律软删（deleted_at）；当天记录才允许编辑，跨天改动要写补记。
"""

from __future__ import annotations

from qige.core.contracts import Entry, EntryKind


class JournalService:
    def list_by_date(self, entry_date: str) -> list[Entry]:
        raise NotImplementedError("JournalService.list_by_date")

    def create(self, entry: Entry) -> int:
        """写 entries / habit_logs，事务内完成；成功后广播 ENTRIES_CHANGED。"""
        raise NotImplementedError("JournalService.create")

    def update(self, entry_id: int, patch: dict) -> None:
        raise NotImplementedError("JournalService.update")

    def delete(self, entry_id: int) -> None:
        """软删：短时间内可撤销。"""
        raise NotImplementedError("JournalService.delete")

    def streak(self, habit_id: int, today: str) -> int:
        """连续天数：从今天（或昨天）往前找连续 done=1 的日期，一旦中断即停。"""
        raise NotImplementedError("JournalService.streak")

    def week_dots(self, habit_id: int, iso_week: str) -> list[bool]:
        """周打卡点：按 ISO 周一至周日聚合。"""
        raise NotImplementedError("JournalService.week_dots")

    def export(self, fmt: str, date_from: str, date_to: str) -> bytes:
        """导出 Markdown / JSON；共享前由用户选择范围，默认不外发。"""
        raise NotImplementedError("JournalService.export")

    def kinds(self) -> tuple[EntryKind, ...]:
        return tuple(EntryKind)
