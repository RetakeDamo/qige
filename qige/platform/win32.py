"""user32 直连（ctypes）：分层、点击穿透、置顶、桌面图标显隐。

只暴露描述性的函数，不把 hwnd 细节抛给上层。
"""

from __future__ import annotations

import sys

GWL_EXSTYLE = -20
WS_EX_LAYERED = 0x00080000
WS_EX_TOOLWINDOW = 0x00000080
HTTRANSPARENT = -1


def is_windows() -> bool:
    return sys.platform == "win32"


def make_layered(hwnd: int, alpha: int = 255) -> bool:
    """SetWindowLongW(GWL_EXSTYLE, WS_EX_LAYERED) + SetLayeredWindowAttributes。"""
    raise NotImplementedError("win32.make_layered")


def set_click_through(hwnd: int, enabled: bool = True) -> bool:
    """点击穿透靠 WM_NCHITTEST 返回 HTTRANSPARENT；纯 Win32 无逐区域方案，
    因此按“空白区 → 通知 shell 转穿透”的方式做，见 set_hit_regions。"""
    raise NotImplementedError("win32.set_click_through")


def set_hit_regions(hwnd: int, rects: list[tuple[int, int, int, int]]) -> None:
    """登记可交互区域（卡片、搜索框、组件），区域外的点落到壁纸/桌面。"""
    raise NotImplementedError("win32.set_hit_regions")


def keep_topmost(hwnd: int, topmost: bool = True) -> None:
    raise NotImplementedError("win32.keep_topmost")


def hide_desktop_icons(hidden: bool = True) -> bool:
    """Show Desktop Icons 的显隐；退出/崩溃后必须能恢复。"""
    raise NotImplementedError("win32.hide_desktop_icons")


def get_dpi_for_window(hwnd: int) -> int:
    raise NotImplementedError("win32.get_dpi_for_window")
