"""临时中转：接收拖入文件，标记「待整理」，随后批量或逐个归入收纳盒。

这里只登记与状态流转，实际移动仍走 organizer_service。
"""

from __future__ import annotations

from pathlib import Path


class InboxService:
    def mark_pending(self, paths: list[Path]) -> list[int]:
        """只登记，不移动。重复拖入同一文件应幂等。"""
        raise NotImplementedError("InboxService.mark_pending")

    def list_pending(self) -> list[dict]:
        raise NotImplementedError("InboxService.list_pending")

    def commit(self, item_ids: list[int], box_id: int | None = None) -> list[int]:
        """批量归入：box_id=None 时交给规则引擎判定。"""
        raise NotImplementedError("InboxService.commit")

    def clear_finished(self) -> int:
        """清掉已完成记录（不动真实文件），返回清理条数。"""
        raise NotImplementedError("InboxService.clear_finished")
