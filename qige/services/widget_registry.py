"""组件注册：扫 widgets/、校验 manifest、生成组件库清单。

失败策略：单个组件不合法只跳过它并记日志，绝不影响主窗口启动。
版本策略：manifest.api_version < min_api_version 时在组件库标记「需要升级」，仍可查看不可添加。
"""

from __future__ import annotations

from qige.core.contracts import WidgetManifest


class WidgetRegistry:
    def scan(self, root=None) -> list[WidgetManifest]:  # type: ignore[no-untyped-def]
        """遍历 widgets/*/manifest.json；root 默认包内目录，另接受 plugins/ 第三方目录。"""
        raise NotImplementedError("WidgetRegistry.scan")

    def validate(self, manifest: WidgetManifest) -> list[str]:
        """schema、语义版本、权限白名单、entry 文件是否存在。返回错误列表。"""
        raise NotImplementedError("WidgetRegistry.validate")

    def get(self, widget_id: str) -> WidgetManifest | None:
        raise NotImplementedError("WidgetRegistry.get")

    def categories(self) -> dict[str, list[WidgetManifest]]:
        """组件库按 category 分组，附带已放置数量由 UI 自己算。"""
        raise NotImplementedError("WidgetRegistry.categories")

    def register(self, manifest: WidgetManifest) -> None:
        """刷新时增量注册；同 id 版本更高才覆盖。"""
        raise NotImplementedError("WidgetRegistry.register")
