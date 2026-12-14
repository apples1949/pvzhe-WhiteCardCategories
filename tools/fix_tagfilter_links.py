# -*- coding: utf-8 -*-
"""修「标签筛选」表的互跳超链接（2.21.0 删行时 openpyxl 不会同步搬移超链接）。

背景：本轮在「标签筛选」里删掉了「抽奖盒子 / 辣椒」那一行（用 `ws.delete_rows`），
值随行上移，但**超链接没有跟着上移** ⇒ 被删行之后的链接整体错位一格（跳到上一株的图鉴）。
本脚本按「序号」列重算每一行的跳转目标：序号 N 的植物在「图鉴说明」里就是第 N+1 行。

用法：python tools/fix_tagfilter_links.py
"""
import sys

from openpyxl import load_workbook
from openpyxl.worksheet.hyperlink import Hyperlink

from pathlib import Path

XLSX = Path(__file__).resolve().parent.parent / "data" / "白卡植物标签表.xlsx"


def main() -> int:
    wb = load_workbook(XLSX)
    ws = wb["标签筛选"]
    fixed = 0
    bad = 0
    for r in range(2, ws.max_row + 1):
        seq = ws.cell(r, 1).value
        if seq is None:
            continue
        try:
            n = int(seq)
        except (TypeError, ValueError):
            bad += 1
            continue
        want = "'图鉴说明'!B%d" % (n + 1)
        cell = ws.cell(r, 2)
        cur = cell.hyperlink
        if cur is not None and cur.location == want and cur.target is None:
            continue
        cell.hyperlink = Hyperlink(ref=cell.coordinate, location=want, tooltip=None, display=None)
        # 保持下划线 + 蓝色（与既有跳转单元格观感一致）
        cell.style = "Hyperlink"
        fixed += 1
    wb.save(XLSX)
    print("已修正超链接 %d 处（序号异常 %d 处）" % (fixed, bad))
    return 0


if __name__ == "__main__":
    sys.exit(main())
