"""选中框与 8 个控制点。

四角 + 四边共 8 个手柄；尺寸 4×9 / 563×536 px（概念稿基准）。
只负责画和命中判定，几何运算交给 DashboardCanvas。
"""

from __future__ import annotations

HANDLES: tuple[str, ...] = ("nw", "n", "ne", "e", "se", "s", "sw", "w")


class SelectionFrame:
    def attach(self, rect_px: tuple[int, int, int, int]) -> None:
        raise NotImplementedError("SelectionFrame.attach")

    def detach(self) -> None:
        raise NotImplementedError("SelectionFrame.detach")

    def handle_at(self, x: float, y: float) -> str | None:
        """命中手柄返回 HANDLES 中的方向，落在框内返回 "move"，其余 None。"""
        raise NotImplementedError("SelectionFrame.handle_at")

    def set_cursor(self, handle: str | None) -> None:
        """按方向切光标；非编辑态恢复箭头。"""
        raise NotImplementedError("SelectionFrame.set_cursor")
