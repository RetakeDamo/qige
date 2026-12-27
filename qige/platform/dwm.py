"""dwmapi：材质尝试与回退。

v3 第 09 页：Win11 走 DWMWA_SYSTEMBACKDROP_TYPE，Win10 只能靠 alpha 叠加；
任何 DWM 调用失败都必须静默回退到「alpha 半透明 + 细边 + 柔影」，不允许主流程抛错。
"""

from __future__ import annotations

DWMWA_USE_IMMERSIVE_DARK_MODE = 20
DWMWA_WINDOW_CORNER_PREFERENCE = 33
DWMWA_SYSTEMBACKDROP_TYPE = 38


def windows_build() -> int:
    """返回 Windows build 号（22000+ 视为 Win11 材质可用）。"""
    raise NotImplementedError("dwm.windows_build")


def try_acrylic(hwnd: int) -> bool:
    """成功返回 True；任何 HRESULT 失败都返回 False，由调用方回退。"""
    raise NotImplementedError("dwm.try_acrylic")


def try_mica(hwnd: int) -> bool:
    raise NotImplementedError("dwm.try_mica")


def rounded_corners(hwnd: int, radius_hint: int = 2) -> bool:
    raise NotImplementedError("dwm.rounded_corners")


def reset(hwnd: int) -> None:
    """关闭材质，退出前调用，避免残留亚克力效果。"""
    raise NotImplementedError("dwm.reset")
