"""启动流水线。骨架阶段整条链路只有签名。

顺序（v3 第 10 页「启动刷新策略」）：
    1 paths.ensure()                      目录
    2 db.connect() + migrate()            先读 SQLite 快照，界面能秒开
    3 layout_service.load()               默认布局
       widget_registry.scan()             扫 widgets/ 校验 manifest
    4 shell.overlay_window.show()         透明窗口
    5 workers 预热：扫描桌面 / 刷新缩略图 / 建索引（后台，不阻塞第一帧）
    6 event_bus 增量更新 UI
"""

from __future__ import annotations

from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from qige.main import LaunchOptions


def run(opts: "LaunchOptions") -> int:
    """返回进程退出码。骨架阶段直接抛未实现，由 main 捕获并打印下一步。"""
    raise NotImplementedError(
        "bootstrap.run：需依次串联 paths → db → layout/widget_registry → overlay_window"
    )


def create_context(opts: "LaunchOptions"):  # type: ignore[no-untyped-def]
    """组装 SharedContext（storage / clock / notify / theme / logger / workers）。

    组件只能拿到 Context，不能拿到具体 service 实例——这样组件才能被单独测试与热替换。
    """
    raise NotImplementedError("bootstrap.create_context")


def recover_pending() -> int:
    """--recover：重放 undo_log 中未完成的事务，返回恢复条数。"""
    raise NotImplementedError("bootstrap.recover_pending")
