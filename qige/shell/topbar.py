"""顶部栏：问候、搜索框、新建收纳盒、整理布局、通知。

交互注意：搜索框获得焦点时不能把点击穿透打开，否则用户点不到输入框。
"""

from __future__ import annotations


class TopBar:
    def __init__(self) -> None:
        pass

    def bind(self, on_search, on_new_box, on_edit_layout, on_notice) -> None:  # type: ignore[no-untyped-def]
        """把按钮回调接到 services；本类不直接 import 任何 service。"""
        raise NotImplementedError("TopBar.bind")

    def set_greeting(self, text: str) -> None:
        """早上好/下午好 + 用户名，按本地时间算。"""
        raise NotImplementedError("TopBar.set_greeting")

    def focus_search(self) -> None:
        """Ctrl+F / 点搜索框：临时暂停点击穿透。"""
        raise NotImplementedError("TopBar.focus_search")
