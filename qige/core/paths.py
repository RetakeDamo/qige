"""目录约定。数据与应用安装分离：卸载程序不动用户的收纳记录（v3 第 10 页）。

%LOCALAPPDATA%\\Qige\\           应用私有
    qige.db / settings.json / icons / thumbs / logs / plugins
%USERPROFILE%\\Documents\\QigeLibrary\\   用户可见
    工作 \\ 资料 \\ 素材 \\ InBox
"""

from __future__ import annotations

import os
import sys
from dataclasses import dataclass
from pathlib import Path


@dataclass(slots=True, frozen=True)
class AppPaths:
    root: Path

    @property
    def db(self) -> Path:
        return self.root / "qige.db"

    @property
    def settings(self) -> Path:
        return self.root / "settings.json"

    @property
    def icons(self) -> Path:
        return self.root / "icons"

    @property
    def thumbs(self) -> Path:
        return self.root / "thumbs"

    @property
    def logs(self) -> Path:
        return self.root / "logs"

    @property
    def plugins(self) -> Path:
        return self.root / "plugins"

    def ensure(self) -> None:
        """创建缺失目录。启动流水线第 1 步调用。"""
        for directory in (self.root, self.icons, self.thumbs, self.logs, self.plugins):
            directory.mkdir(parents=True, exist_ok=True)


@dataclass(slots=True, frozen=True)
class LibraryPaths:
    root: Path

    @property
    def inbox(self) -> Path:
        return self.root / "InBox"

    def ensure(self) -> None:
        """创建收纳根目录和 InBox；收纳盒目录由后续数据层按 boxes 表创建。"""
        self.root.mkdir(parents=True, exist_ok=True)
        self.inbox.mkdir(parents=True, exist_ok=True)

    @property
    def boxes(self) -> tuple[Path, ...]:
        """收纳盒对应的真实文件夹（工作 / 资料 / 素材 …），运行时从 box 表读，不写死。"""
        raise NotImplementedError("LibraryPaths.boxes")


def app_paths() -> AppPaths:
    base = os.environ.get("LOCALAPPDATA") or (Path.home() / "AppData" / "Local")
    return AppPaths(Path(base) / "Qige")


def library_paths() -> LibraryPaths:
    return LibraryPaths(Path.home() / "Documents" / "QigeLibrary")


def resources_dir() -> Path:
    """包内资源（字体 / 图标 / QML 主题）。打包后由 PyInstaller 的 _MEIPASS 指回。"""
    bundle_root = getattr(sys, "_MEIPASS", None)
    if bundle_root is not None:
        root = Path(bundle_root)
        candidates = (root / "qige" / "resources", root / "resources")
        for candidate in candidates:
            if candidate.is_dir():
                return candidate
        return candidates[0]

    return Path(__file__).resolve().parent.parent / "resources"
