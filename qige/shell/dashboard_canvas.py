"""桌面画布：12×16 网格 + 组件摆放 + 拖动缩放 + 撤销（v3 第 08 页）。

职责边界：
- 只处理指针、几何、吸附、预览；坐标换算是纯函数，不落库；
- 提交时调 LayoutService.save()，自己不做事务；
- 碰撞检测在这一层给即时反馈，最终校验以 LayoutService 为准。
"""

from __future__ import annotations

from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from qige.core.contracts import GridMode, GridRect, LayoutItem


class DashboardCanvas:
    """承载所有 component 的容器，坐标系是整数网格（col/row 1 起算）。"""

    def __init__(self, cols: int = 12, rows: int = 16, gap: int = 22) -> None:
        self.cols = cols
        self.rows = rows
        self.gap = gap

    # -- 布局 ------------------------------------------------------

    def load_layout(self, items: list["LayoutItem"]) -> None:
        """按 LayoutItem 实例化 widget_host 并摆放。缺组件时跳过并记日志。"""
        raise NotImplementedError("DashboardCanvas.load_layout")

    def add_widget(self, widget_id: str, rect: "GridRect") -> None:
        """从组件库拖入 / 点击「+」后调用；位置冲突则自动找最近空格。"""
        raise NotImplementedError("DashboardCanvas.add_widget")

    def remove_widget(self, widget_id: str) -> None:
        raise NotImplementedError("DashboardCanvas.remove_widget")

    # -- 交互 ------------------------------------------------------

    def set_mode(self, mode: "GridMode") -> None:
        """进入编辑态才显示网格线与选中手柄；退出时清掉所有临时态。"""
        raise NotImplementedError("DashboardCanvas.set_mode")

    def hit_test(self, x: float, y: float) -> str | None:
        """像素 → widget_id。空白返回 None，交给窗口做点击穿透。"""
        raise NotImplementedError("DashboardCanvas.hit_test")

    def begin_drag(self, widget_id: str, handle: str | None = None) -> None:
        """handle=None 表示整体移动，否则为 n/s/e/w/ne/nw/se/sw 八向缩放。"""
        raise NotImplementedError("DashboardCanvas.begin_drag")

    def update_drag(self, dx: int, dy: int) -> None:
        """按指针位移算落点格，四舍五入；只更新预览层，不写数据。"""
        raise NotImplementedError("DashboardCanvas.update_drag")

    def commit_drag(self) -> None:
        """松手：校验（越界 / 碰撞 / min_size）→ 乐观应用 → LayoutService.save()。

        失败回滚并把卡片抖回原位；成功压一条 undo 记录。
        """
        raise NotImplementedError("DashboardCanvas.commit_drag")

    def cancel_drag(self) -> None:
        """Esc / 右键：本次操作回到起始几何。"""
        raise NotImplementedError("DashboardCanvas.cancel_drag")

    def reflow(self, scale: float) -> None:
        """窗口尺寸或 DPR 变化时按 min(w/1920, h/1200) 等比适配。"""
        raise NotImplementedError("DashboardCanvas.reflow")
