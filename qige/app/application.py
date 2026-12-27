"""QApplication 级别的进程状态。

只负责四件事，别塞业务：
- 单实例（QLocalServer 命名管道，第二次启动把主窗口唤到前台）
- 托盘图标与菜单（退出 = 隐藏窗口还是真退出，由设置决定）
- 高 DPI 策略（Qt6 默认按屏适配，这里只管 rounding policy 与 scale factor 回读）
- 全局主题（resources/qml/theme 的配色与字体注入）
"""

from __future__ import annotations

from dataclasses import dataclass


@dataclass(slots=True)
class AppState:
    started_at: float = 0.0
    tray_available: bool = False
    single_instance: bool = False
    dpr: float = 1.0


class QigeApplication:
    """对 QApplication 的薄包装。骨架阶段不 import PySide6，构造即未实现。"""

    def __init__(self, safe_mode: bool = False) -> None:
        self.safe_mode = safe_mode
        self.state = AppState()

    def boot(self, argv: list[str]) -> int:
        """创建 QApplication、抢单实例锁、装主题与托盘，返回 exec() 的退出码。"""
        raise NotImplementedError("QigeApplication.boot")

    def show_main(self) -> None:
        """把已存在的实例唤到前台（第二次启动时）。"""
        raise NotImplementedError("QigeApplication.show_main")

    def quit(self, code: int = 0) -> None:
        raise NotImplementedError("QigeApplication.quit")
