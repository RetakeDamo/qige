"""组件尺寸与 v3 默认布局的一致性测试（仅标准库，可直接用 unittest 运行）。"""

from __future__ import annotations

import json
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from qige.core.contracts import DEFAULT_LAYOUT, GRID_COLS, GRID_ROWS, LayoutItem  # noqa: E402
from qige.widgets import WIDGET_IDS  # noqa: E402

WIDGETS_DIR = ROOT / "qige" / "widgets"

# v3 概念稿 / PDF 第 08 页的默认坐标（col, row, col_span, row_span），1 起算。
EXPECTED_V3_LAYOUT: dict[str, tuple[int, int, int, int]] = {
    "work_box": (1, 1, 5, 16),
    "today_rhythm": (6, 1, 4, 9),
    "clock_weather": (10, 1, 3, 5),
    "inbox": (10, 9, 3, 8),
}


def load_manifests() -> dict[str, dict]:
    manifests: dict[str, dict] = {}
    for folder in sorted(p for p in WIDGETS_DIR.iterdir() if p.is_dir()):
        manifest_path = folder / "manifest.json"
        if not manifest_path.is_file():
            continue
        with manifest_path.open(encoding="utf-8") as fh:
            manifests[folder.name] = json.load(fh)
    return manifests


def overlaps(a: LayoutItem, b: LayoutItem) -> bool:
    ra, rb = a.rect, b.rect
    return not (
        ra.col + ra.col_span <= rb.col
        or rb.col + rb.col_span <= ra.col
        or ra.row + ra.row_span <= rb.row
        or rb.row + rb.row_span <= ra.row
    )


class WidgetLayoutContractTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.manifests = load_manifests()
        cls.by_id = {item.widget_id: item for item in DEFAULT_LAYOUT}

    def test_default_layout_matches_v3_spec(self) -> None:
        actual = {
            item.widget_id: (item.rect.col, item.rect.row, item.rect.col_span, item.rect.row_span)
            for item in DEFAULT_LAYOUT
        }
        self.assertEqual(actual, EXPECTED_V3_LAYOUT)
        self.assertEqual(set(self.by_id), set(WIDGET_IDS))

    def test_manifest_default_size_matches_layout_span(self) -> None:
        self.assertEqual(set(self.manifests), set(EXPECTED_V3_LAYOUT))
        for widget_id, manifest in self.manifests.items():
            with self.subTest(widget=widget_id):
                self.assertEqual(manifest["id"], widget_id)
                size = manifest["default_size"]
                rect = self.by_id[widget_id].rect
                self.assertEqual(
                    (size["cols"], size["rows"]),
                    (rect.col_span, rect.row_span),
                    "manifest.default_size 必须与 v3 默认布局跨度一致",
                )
                self.assertTrue((WIDGETS_DIR / widget_id / manifest["entry"]).is_file())

    def test_min_size_and_entry_are_valid(self) -> None:
        for widget_id, manifest in self.manifests.items():
            with self.subTest(widget=widget_id):
                size, minimum = manifest["default_size"], manifest["min_size"]
                self.assertGreaterEqual(minimum["cols"], 1)
                self.assertGreaterEqual(minimum["rows"], 1)
                self.assertLessEqual(minimum["cols"], size["cols"])
                self.assertLessEqual(minimum["rows"], size["rows"])
                entry = (WIDGETS_DIR / widget_id / manifest["entry"]).resolve()
                self.assertTrue(entry.is_relative_to((WIDGETS_DIR / widget_id).resolve()))
                self.assertTrue(entry.is_file())

    def test_default_layout_within_grid_without_overlap(self) -> None:
        for item in DEFAULT_LAYOUT:
            rect = item.rect
            with self.subTest(widget=item.widget_id):
                self.assertGreaterEqual(rect.col, 1)
                self.assertGreaterEqual(rect.row, 1)
                self.assertGreaterEqual(rect.col_span, 1)
                self.assertGreaterEqual(rect.row_span, 1)
                self.assertLessEqual(rect.col + rect.col_span - 1, GRID_COLS)
                self.assertLessEqual(rect.row + rect.row_span - 1, GRID_ROWS)
        for i, first in enumerate(DEFAULT_LAYOUT):
            for second in DEFAULT_LAYOUT[i + 1 :]:
                with self.subTest(first=first.widget_id, second=second.widget_id):
                    self.assertFalse(overlaps(first, second))


if __name__ == "__main__":
    unittest.main()
