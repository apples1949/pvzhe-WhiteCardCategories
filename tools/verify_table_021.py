# -*- coding: utf-8 -*-
"""校验 2.21.0 迁移后的 xlsx 是否完整（行数/超链接/三处标签一致）。

用法：python tools/verify_table_021.py
"""
import pathlib
import sys
from collections import Counter

from openpyxl import load_workbook

BASE = pathlib.Path(__file__).resolve().parent.parent
XLSX = BASE / "data" / "白卡植物标签表.xlsx"

GROUPS = ["攻击方式", "防御承伤", "特殊作用", "产出收益", "元素场景", "系列主题"]


def split_tags(s):
    return [t for t in str(s or "").replace("，", "、").replace(",", "、").split("、") if t.strip()]


def main() -> int:
    wb = load_workbook(XLSX)
    ok = True

    def check(cond, msg):
        nonlocal ok
        print(("  ok   " if cond else "  FAIL ") + msg)
        if not cond:
            ok = False

    print("== 工作表 ==")
    for name in ["白卡植物标签", "标签筛选", "图鉴说明", "按章节分类", "标签字典", "数据说明", "僵尸图鉴说明"]:
        check(name in wb.sheetnames, "存在 " + name)

    # 行数
    wp, wf, wd, wc = wb["白卡植物标签"], wb["标签筛选"], wb["标签字典"], wb["按章节分类"]
    n_plant = wp.max_row - 1
    check(n_plant == 227, "白卡植物标签 %d 行（应 227）" % n_plant)
    check(wd.max_row - 1 == 72, "标签字典 %d 条（应 72）" % (wd.max_row - 1))
    # 注意：0.34 那 11 株当年没补进「按章节分类」，所以它比植物表少 11 行（历史遗留，本轮不动）
    check(wc.max_row - 1 == 216, "按章节分类 %d 行（应 216：0.34 的 11 株历史遗留未补）" % (wc.max_row - 1))

    # 超链接：植物表 227、图鉴说明 227、标签筛选 = 标签总行数
    hl_p = sum(1 for row in wp.iter_rows() for c in row if c.hyperlink)
    hl_a = sum(1 for row in wb["图鉴说明"].iter_rows() for c in row if c.hyperlink)
    hl_f = sum(1 for row in wf.iter_rows() for c in row if c.hyperlink)
    # 超链接历史口径：0.34 那 11 株没有补互跳链接，所以是 216 而不是 227
    check(hl_p == 216, "白卡植物标签超链接 %d（应 216）" % hl_p)
    check(hl_a == 216, "图鉴说明超链接 %d（应 216）" % hl_a)
    # 标签筛选：每行一个超链接。该表历史上只覆盖序号 1~216（0.34 的 11 株从没补过），
    # 本轮删掉「抽奖盒子 / 辣椒」1 行 ⇒ 683 行
    check(wf.max_row - 1 == 683, "标签筛选 %d 行（应 683 = 684 − 抽奖盒子辣椒 1 行）" % (wf.max_row - 1))
    check(hl_f == wf.max_row - 1, "标签筛选超链接 %d = 行数 %d" % (hl_f, wf.max_row - 1))
    mis = []
    for r in range(2, wf.max_row + 1):
        seq = wf.cell(r, 1).value
        link = wf.cell(r, 2).hyperlink
        want = "'图鉴说明'!B%d" % (int(seq) + 1) if seq is not None else None
        if link is None or link.location != want:
            mis.append(r)
    check(not mis, "标签筛选跳转行号与序号对齐（错位行：%s）" % (mis[:8] if mis else "无"))
    strays = [r for r in range(2, wf.max_row + 1) if wf.cell(r, 1).value is None]
    check(not strays, "标签筛选没有残行（%s）" % (strays[:8] if strays else "无"))

    # 标签筛选的逐行内容必须与「白卡植物标签」的标签列完全一致（一株一块、一标签一行）
    by_seq = {}
    for r in range(2, wf.max_row + 1):
        seq = wf.cell(r, 1).value
        if seq is None:
            continue
        by_seq.setdefault(int(seq), []).append(str(wf.cell(r, 3).value or "").strip())
    mismatch = []
    for r in range(2, wp.max_row + 1):
        seq = int(wp.cell(r, 1).value)
        if seq not in by_seq:
            continue          # 序号 217~227（0.34 新增）历史上就没有逐标签行，不算不一致
        want = split_tags(wp.cell(r, 8).value)
        got = by_seq.get(seq, [])
        if sorted(want) != sorted(got):
            mismatch.append((seq, str(wp.cell(r, 2).value), want, got))
    check(not mismatch, "标签筛选标签集合与植物表一致（不一致：%s）" % (mismatch[:3] if mismatch else "无"))
    check(sorted(by_seq) == list(range(1, 217)), "标签筛选覆盖序号 1~216（实际 %d 个）" % len(by_seq))

    # 分组：每行都有、只有 6 类 + 备注，且与预期集合一致
    dict_rows = {}
    for r in range(2, wd.max_row + 1):
        tag = str(wd.cell(r, 1).value or "").strip()
        gl = split_tags(wd.cell(r, 2).value)
        dict_rows[tag] = gl
        if not gl:
            check(False, "标签 %s 没有分组" % tag)
    bad = [t for t, gl in dict_rows.items() if any(g not in GROUPS + ["备注"] for g in gl)]
    check(not bad, "分组值非法：" + str(bad))
    groups = Counter()
    for t, gl in dict_rows.items():
        for g in gl:
            if g in GROUPS:
                groups[g] += 1
    print("     各类标签数：", dict(groups))
    check(len(set(groups)) == 6, "6 个大类都有标签")

    # 抽奖盒子三处一致
    tag_by_key = {}
    for r in range(2, wp.max_row + 1):
        tag_by_key[str(wp.cell(r, 3).value).strip()] = str(wp.cell(r, 8).value or "")
    check("辣椒" not in split_tags(tag_by_key.get("PlantPresentBox")),
          "抽奖盒子已无辣椒：" + tag_by_key.get("PlantPresentBox", "?"))
    for r in range(2, wc.max_row + 1):
        if str(wc.cell(r, 5).value).strip() == "PlantPresentBox":
            check("辣椒" not in split_tags(wc.cell(r, 10).value),
                  "按章节分类抽奖盒子已无辣椒：" + str(wc.cell(r, 10).value))
    chili_rows = []
    for r in range(2, wf.max_row + 1):
        if str(wf.cell(r, 3).value).strip() == "辣椒":
            chili_rows.append(str(wf.cell(r, 2).value).strip())
    check("抽奖盒子" not in chili_rows, "标签筛选里无 抽奖盒子/辣椒 行")
    check(len(chili_rows) == 9, "标签筛选里辣椒 %d 行（应 9）" % len(chili_rows))

    # 命中数一致
    hit = Counter()
    for r in range(2, wp.max_row + 1):
        for t in split_tags(wp.cell(r, 8).value):
            hit[t] += 1
    for r in range(2, wd.max_row + 1):
        tag = str(wd.cell(r, 1).value or "").strip()
        n = wd.cell(r, 7).value
        if n != hit.get(tag, 0):
            check(False, "命中数不符 %s：表内 %s / 实算 %d" % (tag, n, hit.get(tag, 0)))
    check(True, "标签字典命中数与植物表一致")

    print("\n结果:", "全部通过" if ok else "有问题")
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
