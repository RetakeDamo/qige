"""栖格进程入口。

只做三件事：解析启动模式 → 分层自检 → 交给 app.bootstrap。
骨架阶段不创建任何窗口、不落盘，bootstrap 会明确抛出 NotImplementedError。
"""

from __future__ import annotations

import argparse
import importlib
import os
import sys
from dataclasses import dataclass, field


def configure_utf8() -> None:
    """Configure UTF-8 for process environment and console streams on Windows."""
    os.environ["PYTHONIOENCODING"] = "utf-8"
    os.environ["PYTHONUTF8"] = "1"

    for stream in (sys.stdin, sys.stdout, sys.stderr):
        if stream is not None and hasattr(stream, "reconfigure"):
            stream.reconfigure(encoding="utf-8", errors="replace")


configure_utf8()

BANNER = r"""
 栖格 QIGE · desktop organizer   v3 工程骨架
 L1 shell / L2 widgets / L3 services / L4 data / L5 platform
"""

# 骨架自检清单：模块路径 → 所属层。改目录时同步这里，避免“文件在但没接进架构”。
LAYER_MAP: dict[str, tuple[str, ...]] = {
    "L1 shell": (
        "qige.shell.overlay_window",
        "qige.shell.topbar",
        "qige.shell.left_rail",
        "qige.shell.dashboard_canvas",
        "qige.shell.widget_host",
        "qige.shell.edit_bar",
        "qige.shell.selection_frame",
        "qige.shell.library_drawer",
    ),
    "L2 widgets": (
        "qige.widgets.clock_weather",
        "qige.widgets.today_rhythm",
        "qige.widgets.inbox",
        "qige.widgets.work_box",
    ),
    "L3 services": (
        "qige.services.desktop_scanner",
        "qige.services.app_catalog",
        "qige.services.organizer_service",
        "qige.services.rules_engine",
        "qige.services.inbox_service",
        "qige.services.journal_service",
        "qige.services.search_service",
        "qige.services.widget_registry",
        "qige.services.layout_service",
        "qige.services.reminder_service",
        "qige.services.undo_service",
    ),
    "L4 data": (
        "qige.data.db",
        "qige.data.repositories",
    ),
    "L5 platform": (
        "qige.platform.win32",
        "qige.platform.dwm",
        "qige.platform.file_watcher",
        "qige.platform.shell_link",
        "qige.platform.known_folders",
        "qige.platform.notifications",
    ),
    "core": (
        "qige.core.contracts",
        "qige.core.event_bus",
        "qige.core.workers",
        "qige.core.paths",
        "qige.core.log",
    ),
}

# 第三方依赖 → 用到它的层。--dry-run 时只报告状态，不装任何东西。
DEPENDENCIES: dict[str, str] = {
    "PySide6": "L1 shell / L2 widgets",
    "watchdog": "L3 scanner / L5 file_watcher",
    "PIL": "L3 thumbnails",
    "rapidfuzz": "L3 search",
    "pypinyin": "L3 search",
    "loguru": "core.log",
}


@dataclass(slots=True)
class LaunchOptions:
    dry_run: bool = False
    safe_mode: bool = False  # 跳过透明分层与点击穿透，普通窗口启动（P0 降级）
    recover: bool = False  # 重放 undo_log，恢复上次未完成事务
    extra: list[str] = field(default_factory=list)


def parse_args(argv: list[str] | None = None) -> LaunchOptions:
    parser = argparse.ArgumentParser(prog="qige", description="栖格 · 透明悬浮桌面收纳")
    parser.add_argument("--dry-run", action="store_true", help="只做分层与依赖自检，不进入启动流水线")
    parser.add_argument("--safe-mode", action="store_true", help="关闭透明/穿透等平台特性")
    parser.add_argument("--recover", action="store_true", help="启动前恢复未完成事务")
    parser.add_argument("--version", action="store_true", help="打印版本")
    ns = parser.parse_args(argv)
    if ns.version:
        from qige import __version__

        print(f"qige {__version__}")
        raise SystemExit(0)
    return LaunchOptions(
        dry_run=ns.dry_run, safe_mode=ns.safe_mode, recover=ns.recover
    )


def check_layers() -> list[str]:
    """逐层 import，返回缺失模块列表。骨架阶段 import 不触发任何副作用。"""
    missing: list[str] = []
    for layer, modules in LAYER_MAP.items():
        print(f"\n[{layer}]")
        for name in modules:
            try:
                importlib.import_module(name)
            except Exception as exc:  # noqa: BLE001 — 自检要吞掉全部异常并继续
                missing.append(name)
                print(f"  ✗ {name:<34} {type(exc).__name__}: {exc}")
            else:
                print(f"  ✓ {name}")
    return missing


def check_dependencies() -> list[str]:
    print("\n[dependencies]")
    missing: list[str] = []
    for module, used_by in DEPENDENCIES.items():
        try:
            importlib.import_module(module)
        except Exception:  # noqa: BLE001
            missing.append(module)
            print(f"  ✗ {module:<12} 未安装  ← {used_by}")
        else:
            print(f"  ✓ {module:<12} 已安装  ← {used_by}")
    return missing


def main(argv: list[str] | None = None) -> int:
    opts = parse_args(argv)
    print(BANNER)

    missing_modules = check_layers()
    missing_deps = check_dependencies()

    if missing_modules:
        print(f"\n骨架不完整：{len(missing_modules)} 个模块缺失，先补齐目录再继续。")
        return 1

    if opts.dry_run:
        note = "（含未安装依赖，--dry-run 允许）" if missing_deps else ""
        print(f"\n自检通过{note}：{sum(len(v) for v in LAYER_MAP.values())} 个模块就位，"
              f"{len(LAYER_MAP)} 层。未进入启动流水线。")
        return 0

    if missing_deps:
        print("\n缺少运行依赖，安装后重试：pip install -e .")
        return 2

    # 进入真正的启动流水线（骨架阶段必然抛 NotImplementedError，属预期）
    from qige.app import bootstrap

    try:
        return bootstrap.run(opts)
    except NotImplementedError as exc:
        print(f"\n启动流水线未实现（骨架阶段正常）：{exc}")
        print("下一步：从 P0 开始填 app/bootstrap.py + shell/overlay_window.py。")
        return 0


if __name__ == "__main__":
    sys.exit(main())
