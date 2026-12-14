# -*- coding: utf-8 -*-
"""清掉「标签筛选」里由 `delete_rows` 留下的空壳行（没有序号列的残行）。

`openpyxl` 的 `delete_rows` 只搬单元格值，行的剩余痕迹（这里是一行只有 B 列链接文字的
残行）会留在表尾，导致「标签筛选」比实际多一行。本脚本把**序号列为空**的行删掉。

用法：python tools/clean_tagfilter_tail.py
"""
import sys
from pathlib import Path

from openpyxl import load_workbook

XLSX = Path(__file__).resolve().parent.parent / "data" / "白卡植物标签表.xlsx"


def main() -> int:
    wb = load_workbook(XLSX)
    ws = wb["标签筛选"]
    rows = [r for r in range(2, ws.max_row + 1) if ws.cell(r, 1).value is None]
    if not rows:
        print("没有残行，无需清理")
        return 0
    for r in reversed(rows):
        print("删除残行 %d：%r" % (r, ws.cell(r, 2).value))
        ws.delete_rows(r, 1)
    wb.save(XLSX)
    print("已清理 %d 行" % len(rows))
    return 0


if __name__ == "__main__":
    sys.exit(main())
