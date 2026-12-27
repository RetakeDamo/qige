"""Toast 通知。

优先用 QSystemTrayIcon.showMessage（零依赖）；需要更完整的 Windows 通知中心集成
再上 WinRT（此时才需要额外依赖），骨架期不做。
通知合并：同一类提示在 3 秒内只出一条，避免批量收纳时刷屏。
"""

from __future__ import annotations


def notify(title: str, body: str, level: str = "info") -> None:
    """level: info / warn / error。尊重系统的“勿扰”设置。"""
    raise NotImplementedError("notifications.notify")


def set_tray(tray) -> None:  # type: ignore[no-untyped-def]
    """启动时注入托盘对象；未注入时降级为无提示（只写日志）。"""
    raise NotImplementedError("notifications.set_tray")
