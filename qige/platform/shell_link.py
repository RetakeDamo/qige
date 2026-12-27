""".lnk / 快捷方式解析。

优先 pywin32 的 IShellLink（准），退化为 ctypes 读 Shell Link Header 里的
LinkInfo.LocalBasePath（快但可能取不到）。两者都失败就返回 None。
"""

from __future__ import annotations

from pathlib import Path


def parse(path: Path) -> Path | None:
    """返回目标路径；目录快捷方式同样适用。"""
    raise NotImplementedError("shell_link.parse")


def read_header(path: Path) -> dict:
    """只读 0x4C 字节头：Flags、FileAttributes、时间戳，用于快速判断是否可用。"""
    raise NotImplementedError("shell_link.read_header")


def create(path: Path, target: Path, icon: Path | None = None) -> None:
    """生成快捷方式（仅用于“快捷入口”场景，不替换用户已有文件）。"""
    raise NotImplementedError("shell_link.create")
