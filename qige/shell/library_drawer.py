"""右侧组件库抽屉：分类 + 计数 + 点击添加。

覆盖层打开时，主画布不要抢注意力（v3 第 03 页）：抽屉覆盖右侧，主区降低对比度。
"""

from __future__ import annotations


class LibraryDrawer:
    def open(self) -> None:
        """从 WidgetRegistry 取清单，按 category 分组渲染。"""
        raise NotImplementedError("LibraryDrawer.open")

    def close(self) -> None:
        raise NotImplementedError("LibraryDrawer.close")

    def on_pick(self, widget_id: str) -> None:
        """点击「+」→ DashboardCanvas.add_widget()，由画布决定落点。"""
        raise NotImplementedError("LibraryDrawer.on_pick")

    def refresh_counts(self) -> None:
        """每个条目显示当前已放置数量，便于判断是否重复添加。"""
        raise NotImplementedError("LibraryDrawer.refresh_counts")
