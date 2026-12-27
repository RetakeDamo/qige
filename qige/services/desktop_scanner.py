"""桌面扫描：找出桌面上有什么（P0 的第二个能力）。

只读，不改任何文件。产出 FileRecord 列表，交给 UI 与索引。
监听部分由 platform.file_watcher 提供，本服务只负责“扫描 + 去抖 + 落库”。
"""

from __future__ import annotations

from pathlib import Path

from qige.core.contracts import FileRecord


class DesktopScanner:
    def scan(self, roots: list[Path] | None = None) -> list[FileRecord]:
        """遍历桌面与公共桌面，解析 .lnk 目标、取图标句柄。roots=None 时用 known_folders。"""
        raise NotImplementedError("DesktopScanner.scan")

    def watch(self) -> None:
        """挂 watchdog 监听；事件只投递到 worker，不在监听线程里解析图标。"""
        raise NotImplementedError("DesktopScanner.watch")

    def resolve_shortcut(self, path: Path) -> Path | None:
        """交给 platform.shell_link，失败返回 None 而不是抛异常。"""
        raise NotImplementedError("DesktopScanner.resolve_shortcut")
