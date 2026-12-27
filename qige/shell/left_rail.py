"""左侧导航条：收纳盒入口 + 设置。

固定外壳，不参与自由拖动，也不进 grid 布局（v3 第 03 页「固定外壳」）。
"""

from __future__ import annotations


class LeftRail:
    def load_boxes(self, boxes) -> None:  # type: ignore[no-untyped-def]
        """从 box 表渲染图标列表；数量多时折叠为「更多」。"""
        raise NotImplementedError("LeftRail.load_boxes")

    def set_active(self, box_id: int) -> None:
        raise NotImplementedError("LeftRail.set_active")

    def open_settings(self) -> None:
        raise NotImplementedError("LeftRail.open_settings")
