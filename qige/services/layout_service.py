"""布局与网格服务：自由拖动，确定性存储（v3 第 08 页）。

    layouts         一套布局（cols / rows / gap / updated_at）
    layout_widgets  每套布局内的组件（col / row / span / z_index / config_json）

约束：
- 存整数网格不存像素，DPR 与分辨率变化不需要迁移数据；
- save 必须单事务提交，失败整体回滚；
- 多显示器按 QScreen 标识分别保存，切换屏不互相覆盖。
"""

from __future__ import annotations

from qige.core.contracts import GridRect, LayoutItem


class LayoutService:
    def load(self, name: str = "default") -> list[LayoutItem]:
        """读布局；缺失时用 seed_layout() 种一份默认四组件。"""
        raise NotImplementedError("LayoutService.load")

    def save(self, items: list[LayoutItem], name: str = "default") -> None:
        raise NotImplementedError("LayoutService.save")

    def seed_layout(self, screen_key: str) -> list[LayoutItem]:
        """按 core.contracts.DEFAULT_LAYOUT 返回默认四组件副本。

        坐标（col, row, col_span, row_span）：
        WorkBox (1, 1, 5, 16)、TodayRhythm (6, 1, 4, 9)、
        ClockWeather (10, 1, 3, 5)、Inbox (10, 9, 3, 8)。
        各组件 manifest.default_size 必须与此处跨度一致（由测试校验）。
        """
        raise NotImplementedError("LayoutService.seed_layout")

    def check(self, items: list[LayoutItem]) -> list[str]:
        """越界、重叠、小于 min_size、z_index 冲突。返回问题列表。"""
        raise NotImplementedError("LayoutService.check")

    def find_free_slot(self, size: tuple[int, int], items: list[LayoutItem]) -> GridRect | None:
        """新组件落点：从上到下从左到右找最近的空位。"""
        raise NotImplementedError("LayoutService.find_free_slot")

    def reset(self, name: str = "default") -> None:
        """一键还原默认布局；先把旧布局存成 backup 再用。"""
        raise NotImplementedError("LayoutService.reset")

    def export(self, name: str) -> dict:
        raise NotImplementedError("LayoutService.export")

    def import_(self, data: dict) -> None:
        raise NotImplementedError("LayoutService.import_")
