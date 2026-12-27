"""应用目录：开始菜单扫描、应用清单、底部 Dock 的「常用应用」。

只建立入口映射，不移动也不复制任何程序。
"""

from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path


@dataclass(slots=True)
class AppEntry:
    name: str
    target: Path
    icon_key: str | None = None
    launch_count: int = 0


class AppCatalog:
    def scan_start_menu(self) -> list[AppEntry]:
        """扫开始菜单（含用户级 + 全局）的 .lnk，去重后入库。"""
        raise NotImplementedError("AppCatalog.scan_start_menu")

    def scan_apps_folder(self) -> list[AppEntry]:
        """shell:AppsFolder —— 覆盖 UWP 应用，需要 COM（pywin32 在此处才用得上）。"""
        raise NotImplementedError("AppCatalog.scan_apps_folder")

    def launch(self, entry: AppEntry) -> None:
        """只在用户点击时启动；启动记录用于「最近使用」排序。"""
        raise NotImplementedError("AppCatalog.launch")

    def list_recent(self, limit: int = 8) -> list[AppEntry]:
        raise NotImplementedError("AppCatalog.list_recent")
