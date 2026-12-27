"""收纳引擎：一次拖入，六步完成（v3 第 04 页的协作时序）。

    1 捕获事件  watcher 发现 InBox / 桌面新文件，排除自身产生的写入
    2 等待稳定  连续两次检查大小 / mtime 不变才判定完成
    3 规则判定  rules_engine 按扩展名、名称、来源匹配规则
    4 安全移动  处理重名后 shutil.move；跨盘用 copy+delete；失败进重试队列
    5 落库留痕  items 记录原始路径与目标路径
    6 广播刷新  EventBus.files_changed

失败语义：重试耗尽只提示用户，不强行移动；所有动作先写 undo_log 再执行。
"""

from __future__ import annotations

from pathlib import Path

from qige.core.contracts import FileRecord


class OrganizerService:
    def __init__(self, rules, mover, items_repo, undo, bus) -> None:  # type: ignore[no-untyped-def]
        self.rules = rules
        self.mover = mover
        self.items_repo = items_repo
        self.undo = undo
        self.bus = bus

    def ingest(self, record: FileRecord) -> int | None:
        """跑完六步，返回 item_id；判定为「不处理」时返回 None。"""
        raise NotImplementedError("OrganizerService.ingest")

    def batch(self, records: list[FileRecord]) -> list[int]:
        """批量入口：预演一遍规则，一次性执行并只压一条撤销记录。"""
        raise NotImplementedError("OrganizerService.batch")

    def organize_into_box(self, src: list[Path], box_id: int) -> list[int]:
        """手动归入指定收纳盒（用户拖拽场景），跳过规则判定。"""
        raise NotImplementedError("OrganizerService.organize_into_box")

    def is_stable(self, path: Path, wait_ms: int = 400) -> bool:
        """两次取样大小与 mtime 一致才算稳定；被占用则返回 False。"""
        raise NotImplementedError("OrganizerService.is_stable")
