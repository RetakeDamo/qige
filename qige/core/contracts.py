"""层间唯一契约：DTO、Protocol、事件主题、常量。

v3 的约束：UI 直接调 shell.move 或写 sqlite3 都是禁止的，组件之间也不互相 import。
因此所有跨边界的东西必须先落在这里。

骨架阶段只声明形状，不实现任何 IO。
"""

from __future__ import annotations

from dataclasses import dataclass, field
from enum import StrEnum
from pathlib import Path
from typing import Any, Protocol, Sequence


# ---------------------------------------------------------------- 枚举


class EntryKind(StrEnum):
    """一条时间线记录的三种语义（v3 第 07 页）。"""

    EVENT = "event"  # 日程：开始 / 结束，表示“计划”
    CHECKIN = "checkin"  # 打卡：绑定 habit，表示“完成”
    JOURNAL = "journal"  # 随手记：一句话，表示“想到”


class GridMode(StrEnum):
    DEFAULT = "default"  # 默认桌面：只有卡片 + 固定外壳
    EDIT = "edit"  # 编辑态：网格、手柄、组件库


class PlatformCapability(StrEnum):
    """L5 能力探测结果，shell 据此降级（POC-1/2/3）。"""

    LAYERED_ALPHA = "layered_alpha"  # WS_EX_LAYERED + UpdateLayeredWindow
    CLICK_THROUGH = "click_through"  # WM_NCHITTEST → HTTRANSPARENT
    DWM_ACRYLIC = "dwm_acrylic"  # DwmSetWindowAttribute 材质
    PER_MONITOR_DPI = "per_monitor_dpi"


# ---------------------------------------------------------------- 事件主题


class EventTopic(StrEnum):
    """EventBus 的强类型主题。新增主题必须同时在这里登记。"""

    FILES_CHANGED = "files.changed"  # 桌面 / InBox 文件增删改
    ENTRIES_CHANGED = "entries.changed"  # 日志、打卡、随手记
    LAYOUT_CHANGED = "layout.changed"  # 布局提交 / 重置 / 导入
    WIDGET_REGISTRY_CHANGED = "widgets.changed"  # 组件增删、版本变化
    ORGANIZER_PROGRESS = "organizer.progress"  # 收纳六步的进度
    TRANSACTION_FAILED = "txn.failed"  # 重试耗尽，需要用户决定


# ---------------------------------------------------------------- DTO


@dataclass(slots=True, frozen=True)
class GridRect:
    """整数网格坐标，1 起算。存网格而不是像素，DPR 变化时不用迁移数据。"""

    col: int
    row: int
    col_span: int = 1
    row_span: int = 1


@dataclass(slots=True, frozen=True)
class WidgetManifest:
    """manifest.json 的 Python 侧映射，是组件与宿主之间的唯一契约。"""

    id: str
    name: str
    version: str
    entry: str
    category: str
    default_size: tuple[int, int]
    min_size: tuple[int, int]
    permissions: tuple[str, ...] = ()
    config_schema: dict[str, Any] = field(default_factory=dict)
    api_version: int = 1

    @classmethod
    def from_json(cls, path: Path) -> "WidgetManifest":
        raise NotImplementedError("manifest 解析未实现：含 schema 校验与权限白名单")


@dataclass(slots=True)
class FileRecord:
    """扫描器对桌面一个条目的最小认知。"""

    path: Path
    name: str
    ext: str
    size_bytes: int
    is_dir: bool
    is_shortcut: bool
    target: Path | None = None  # .lnk 解析出的真实目标
    icon_key: str | None = None


@dataclass(slots=True)
class Entry:
    """entries 表的一行：日程 / 打卡 / 随手记共用一条时间线。"""

    id: int
    kind: EntryKind
    title: str
    body: str = ""
    start_at: str | None = None
    end_at: str | None = None
    entry_date: str | None = None
    habit_id: int | None = None
    tags: list[str] = field(default_factory=list)


@dataclass(slots=True)
class LayoutItem:
    """layout_widgets 表的一行。"""

    widget_id: str
    rect: GridRect
    z_index: int = 0
    config: dict[str, Any] = field(default_factory=dict)


# ---------------------------------------------------------------- Protocol

# 下面的 Protocol 就是“接口清单”。实现类放在对应层，签名一旦定下不要随意改。


class FileMover(Protocol):
    """L5 提供，L3 调用。业务层绝不直接 import shutil 去动用户文件。"""

    def move(self, src: Path, dst: Path) -> None: ...
    def restore(self, src: Path, dst: Path) -> None: ...
    def exists(self, path: Path) -> bool: ...


class EntryRepositoryLike(Protocol):
    """L4 提供，L3 调用。只有一个职责：读写 entries / habits / habit_logs。"""

    def list_by_date(self, entry_date: str) -> Sequence[Entry]: ...
    def upsert(self, entry: Entry) -> int: ...
    def soft_delete(self, entry_id: int) -> None: ...


class LayoutStore(Protocol):
    """L4 提供，L3 调用。save 必须是单事务，失败整体回滚。"""

    def load(self, name: str) -> Sequence[LayoutItem]: ...
    def save(self, name: str, items: Sequence[LayoutItem]) -> None: ...


class FileWatcher(Protocol):
    """L5 提供，L3 订阅。回调只投递事件，不在监听线程里做重活。"""

    def start(self, roots: Sequence[Path], on_change: Any) -> None: ...
    def stop(self) -> None: ...


class ShellBridge(Protocol):
    """L1 暴露给 L3 的唯一出口：只做“呈现”，不承载业务。"""

    def show_notice(self, text: str, level: str = "info") -> None: ...
    def set_mode(self, mode: GridMode) -> None: ...


# ---------------------------------------------------------------- 常量

GRID_COLS = 12
GRID_ROWS = 16
GRID_GAP = 22
BASE_CANVAS = (1920, 1200)

# v3 默认桌面布局（列 / 行从 1 起算）。这是四组件初始摆放的唯一来源；
# LayoutService.seed_layout() 应直接返回它的副本，manifest.default_size 必须与其跨度一致。
DEFAULT_LAYOUT: tuple[LayoutItem, ...] = (
    LayoutItem("work_box", GridRect(col=1, row=1, col_span=5, row_span=16), z_index=0),
    LayoutItem("today_rhythm", GridRect(col=6, row=1, col_span=4, row_span=9), z_index=1),
    LayoutItem("clock_weather", GridRect(col=10, row=1, col_span=3, row_span=5), z_index=2),
    LayoutItem("inbox", GridRect(col=10, row=9, col_span=3, row_span=8), z_index=3),
)

PERMISSION_WHITELIST: frozenset[str] = frozenset(
    {"storage.local", "notify", "network", "filesystem.read"}
)

SERVICE_NAMES: tuple[str, ...] = (
    "desktop_scanner",
    "app_catalog",
    "organizer_service",
    "rules_engine",
    "inbox_service",
    "journal_service",
    "search_service",
    "widget_registry",
    "layout_service",
    "reminder_service",
    "undo_service",
)
