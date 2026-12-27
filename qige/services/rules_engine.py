"""规则引擎：把「这个文件该放哪」变成确定性判断。

原则：显式规则优先于启发式；拿不准就留在 InBox，不要瞎归。
规则进 rules 表（match_json / target_box / priority / enabled），界面里可开关与调序。
"""

from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path


@dataclass(slots=True)
class MatchResult:
    box_id: int | None
    rule_id: int | None
    matched_by: str  # ext / name / source / default
    reason: str


class RulesEngine:
    def decide(self, record) -> MatchResult:  # type: ignore[no-untyped-def]
        """按 priority 从高到低匹配，首个命中即返回。"""
        raise NotImplementedError("RulesEngine.decide")

    def load_rules(self) -> list[dict]:
        raise NotImplementedError("RulesEngine.load_rules")

    def dry_run(self, records: list) -> list[MatchResult]:  # type: ignore[no-untyped-def]
        """批量预演：批量操作前先给用户看结果，避免一次错归一片。"""
        raise NotImplementedError("RulesEngine.dry_run")

    def validate(self, rule: dict) -> list[str]:
        """返回错误列表（空 = 通过）：模式非法、目标盒已删除、优先级冲突。"""
        raise NotImplementedError("RulesEngine.validate")

    def default_box_for(self, suffix: str) -> int | None:
        """没有命中任何规则时的兜底：文档 / 图片 / 压缩包 …"""
        raise NotImplementedError("RulesEngine.default_box_for")
