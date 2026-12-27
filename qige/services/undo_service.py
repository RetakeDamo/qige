"""撤销与恢复：所有“动用户文件 / 改布局 / 删记录”的操作都要留痕。

    undo_log(id, op, before_json, after_json, created_at)

三种代价的撤销：
- 删记录：短时内可撤销（软删 + 同步回滚 habit_logs）
- 移动文件：undo_log 还原原路径与目标路径，失败要能“部分成功”并说明
- 改布局：一次提交压一条，Ctrl+Z 逐步回退
"""

from __future__ import annotations

from typing import Any


class UndoService:
    def push(self, op: str, before: dict[str, Any], after: dict[str, Any]) -> int:
        raise NotImplementedError("UndoService.push")

    def undo(self) -> dict[str, Any] | None:
        """回退最近一条，返回被回退的操作；栈空返回 None。"""
        raise NotImplementedError("UndoService.undo")

    def redo(self) -> dict[str, Any] | None:
        raise NotImplementedError("UndoService.redo")

    def replay_unfinished(self) -> int:
        """启动时检查未完成事务（进程被 kill 等），返回处理条数。"""
        raise NotImplementedError("UndoService.replay_unfinished")
