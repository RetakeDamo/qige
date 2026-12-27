"""全局搜索：文件名、收纳盒、应用、标签、日志五类结果统一排序。

实现要点：SQLite FTS5 + rapidfuzz 兜底 + pypinyin 首字母；
结果按「匹配强度 × 最近使用」排序，输入为空时只显示最近使用。
"""

from __future__ import annotations

from dataclasses import dataclass


@dataclass(slots=True)
class SearchHit:
    kind: str  # file / box / app / entry / tag
    title: str
    subtitle: str
    score: float
    payload: dict


class SearchService:
    def query(self, text: str, limit: int = 20) -> list[SearchHit]:
        """空串 → 最近使用；否则 FTS5 匹配，未命中再走模糊。"""
        raise NotImplementedError("SearchService.query")

    def reindex(self, scope: str = "all") -> int:
        """后台重建索引，返回条目数；期间搜索走旧索引，不阻塞。"""
        raise NotImplementedError("SearchService.reindex")

    def pinyin_initials(self, text: str) -> str:
        """「产品规划」→「c p g h」，用于首字母命中。"""
        raise NotImplementedError("SearchService.pinyin_initials")
