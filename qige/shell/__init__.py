"""L1 桌面壳层：固定外壳 + 透明浮层。

只做呈现，不碰文件、不写数据库。所有业务动作都转成 services 调用或事件。

骨架约定：本层模块**不在顶层 import PySide6**（类型用 TYPE_CHECKING），
这样 `python -m qige.main --dry-run` 在没装 Qt 的机器上也能跑通分层自检。
"""

from qige.shell.overlay_window import OverlayWindow  # noqa: F401
from qige.shell.dashboard_canvas import DashboardCanvas  # noqa: F401
