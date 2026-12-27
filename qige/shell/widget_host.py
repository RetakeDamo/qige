"""组件宿主：一个 widget_id 对应一个 QML 实例 + 一条生命周期。

生命周期（v3 第 06 页）：
    发现目录 → 校验 manifest → 实例化入口 → 注入 Context
    → 绑定服务 → 响应 resize → 持久化布局 → dispose()

本类只管装载与销毁；组件的业务逻辑写在组件自己的 service.py 里。
"""

from __future__ import annotations

from typing import Any


class WidgetHost:
    def __init__(self, manifest, context) -> None:  # type: ignore[no-untyped-def]
        self.manifest = manifest
        self.context = context
        self.instance: Any = None

    def load(self) -> None:
        """按 manifest.entry 加载 QML / QWidget；入口缺失时降级成占位卡并记日志。"""
        raise NotImplementedError("WidgetHost.load")

    def bind_services(self) -> None:
        """按 manifest.permissions 注入可用的服务引用（未声明的服务不注入）。"""
        raise NotImplementedError("WidgetHost.bind_services")

    def apply_config(self, config: dict[str, Any]) -> None:
        """写入 layout_widgets.config_json。"""
        raise NotImplementedError("WidgetHost.apply_config")

    def resize(self, width: int, height: int) -> None:
        raise NotImplementedError("WidgetHost.resize")

    def dispose(self) -> None:
        """退订事件、停定时器、释放 QML 对象。必须幂等。"""
        raise NotImplementedError("WidgetHost.dispose")
