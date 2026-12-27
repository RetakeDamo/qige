"""编辑态顶部工具栏：撤销/重做、组件库、完成。

信息分级（v3 第 03 页）：网格与手柄只在编辑态出现；默认桌面不显示。
"""

from __future__ import annotations


class EditBar:
    def show(self, can_undo: bool = False, can_redo: bool = False) -> None:
        raise NotImplementedError("EditBar.show")

    def hide(self) -> None:
        """点「完成」或 Esc 时收起，随后由 OverlayWindow 切回默认模式。"""
        raise NotImplementedError("EditBar.hide")

    def set_dirty(self, dirty: bool) -> None:
        """有未提交改动时给「完成」加提示点，避免用户误以为已保存。"""
        raise NotImplementedError("EditBar.set_dirty")
