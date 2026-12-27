"""透明分层窗口 —— 整个产品的地基（v3 第 09 页）。

窗口层级（由上到下）：普通窗口 / 栖格浮层 / 壁纸引擎 / 桌面图标。
本类是唯一直接调 platform.win32 / platform.dwm 的地方。

分两条实现路线，骨架期只留接口：
A. 原生透明窗口（推荐主线）：PySide6 OverlayWindow + QML + Win32 / DWM
   → 处理窗口层级、焦点、DWM 回退，工作量最大但风险可控
B. WebView（概念原型对照）：QWebEngineView + QWebChannel，直接复用 HTML 概念稿
"""

from __future__ import annotations

from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from qige.core.contracts import GridMode


class OverlayWindow:
    """无边框、分层、可按区域点击穿透的顶层窗口。"""

    def __init__(self, safe_mode: bool = False) -> None:
        self.safe_mode = safe_mode

    # -- 生命周期 --------------------------------------------------

    def create(self) -> None:
        """建窗口：FramelessWindowHint + WA_TranslucentBackground + WS_EX_LAYERED。

        safe_mode 时退回普通可拖动窗口（P0 降级方案），不启用分层与穿透。
        """
        raise NotImplementedError("OverlayWindow.create")

    def show(self) -> None:
        raise NotImplementedError("OverlayWindow.show")

    def restore_desktop_icons(self) -> None:
        """退出 / 崩溃恢复时把隐藏的桌面图标显回来。必须幂等。"""
        raise NotImplementedError("OverlayWindow.restore_desktop_icons")

    # -- 平台特性 --------------------------------------------------

    def enable_click_through(self, enabled: bool = True) -> None:
        """空白区 alpha=0 处点击落到壁纸/桌面：WM_NCHITTEST → HTTRANSPARENT。"""
        raise NotImplementedError("OverlayWindow.enable_click_through")

    def apply_material(self) -> None:
        """尝试 DWM 亚克力；失败静默回退到 alpha 半透明 + 细边 + 柔影。"""
        raise NotImplementedError("OverlayWindow.apply_material")

    def bind_screens(self) -> None:
        """按 QScreen 生成每屏一个窗口；接 screenAdded/Removed、DPI 变化。"""
        raise NotImplementedError("OverlayWindow.bind_screens")

    # -- 模式 ------------------------------------------------------

    def set_mode(self, mode: "GridMode") -> None:
        """默认桌面 ⇄ 编辑态。切换时只改浮层内部状态，不动窗口层叠。"""
        raise NotImplementedError("OverlayWindow.set_mode")
