"""已知文件夹与 .lnk 解析。

KnownFolder 只定位，不改任何东西；公共桌面（Public Desktop）要一起扫，否则别人的快捷方式看不到。
.lnk 解析优先用 IShellLink（COM，pywin32）或 ctypes 解析二进制，失败返回 None。
"""

from __future__ import annotations

from pathlib import Path


def desktop_dirs() -> list[Path]:
    """用户桌面 + 公共桌面。OneDrive 重定向时以 KnownFolder 结果为准。"""
    raise NotImplementedError("known_folders.desktop_dirs")


def library_root() -> Path:
    """%USERPROFILE%\\Documents\\QigeLibrary，不存在则创建。"""
    raise NotImplementedError("known_folders.library_root")


def resolve_lnk(path: Path) -> Path | None:
    """解析快捷方式目标；失败返回 None（图标仍可用，只是不能跟随）。"""
    raise NotImplementedError("known_folders.resolve_lnk")


def is_movable(path: Path) -> bool:
    """系统虚拟图标（此电脑、回收站）只建入口，不移动。"""
    raise NotImplementedError("known_folders.is_movable")
