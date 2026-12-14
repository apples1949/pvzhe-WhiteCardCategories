# -*- coding: utf-8 -*-
"""2.21.0 本轮表格改动（《白卡植物标签表.xlsx》）。

本轮只动**分类体系**与**一处标签**，植物数值/文案零改动：

1. 「标签字典」B 列「分组」
   · 旧：5 类（攻击 / 生产 / 职能 / 系列 / 属性），一个标签只能归一类
   · 新：6 类（攻击方式 / 防御承伤 / 特殊作用 / 产出收益 / 元素场景 / 系列主题）
   · **一个标签可以同时属于多个大类**（用「、」分隔），例如
     坚果/高坚果/南瓜壳 = 防御承伤 + 系列主题；寒冰/辣椒 = 元素场景 + 系列主题；
     猫尾 = 攻击方式 + 系列主题；冰冻 = 特殊作用 + 元素场景
2. 「白卡植物标签」抽奖盒子（PlantPresentBox）去掉「辣椒」标签
   （玩家反馈：它是随机盒子，不是辣椒类植物）→ 同步「标签筛选」「按章节分类」
3. 「标签字典」重算「命中植物数」，「补充说明」记一条 2.21 改动说明
4. 「数据说明」更新「标签分组」口径并追加 2.21.0 记录行

用法：python tools/update_table_021.py
"""
import pathlib
import shutil
from collections import OrderedDict

from openpyxl import load_workbook

BASE = pathlib.Path(__file__).resolve().parent.parent
XLSX = BASE / "data" / "白卡植物标签表.xlsx"
BAK = BASE / "data" / "白卡植物标签表.bak-2.21前.xlsx"

GROUP_ORDER = ["攻击方式", "防御承伤", "特殊作用", "产出收益", "元素场景", "系列主题"]

# 标签 → 新的大类（顺序即「标签字典」的行序，仅用于说明；组内顺序仍按字典行序）
NEW_GROUPS = OrderedDict([
    # ── 攻击方式 ────────────────────────────────
    ("一次性", ["攻击方式"]),
    ("射击", ["攻击方式"]),
    ("近战", ["攻击方式"]),
    ("投抛", ["攻击方式"]),
    ("穿透", ["攻击方式"]),
    ("猫尾", ["攻击方式", "系列主题"]),
    ("发射", ["攻击方式"]),
    ("弹幕", ["攻击方式"]),
    ("滚动攻击", ["攻击方式"]),
    ("后向弹道", ["攻击方式"]),
    ("滚动弹道", ["攻击方式"]),
    # ── 防御承伤 ────────────────────────────────
    ("坚果", ["防御承伤", "系列主题"]),
    ("花盆", ["防御承伤"]),
    ("反击", ["防御承伤"]),
    ("地刺", ["防御承伤"]),
    ("保护伞", ["防御承伤"]),
    ("莲叶", ["防御承伤"]),
    ("南瓜壳", ["防御承伤", "系列主题"]),
    ("高坚果", ["防御承伤", "系列主题"]),
    # ── 特殊作用 ────────────────────────────────
    ("火炬", ["特殊作用"]),
    ("地雷", ["特殊作用"]),
    ("磁力", ["特殊作用"]),
    ("魅惑", ["特殊作用"]),
    ("吹飞", ["特殊作用"]),
    ("冰冻", ["特殊作用", "元素场景"]),
    ("窝瓜", ["特殊作用"]),
    ("成长", ["特殊作用"]),
    ("缠绕", ["特殊作用"]),
    ("大嘴花", ["特殊作用"]),
    ("墓吞", ["特殊作用"]),
    ("治愈", ["特殊作用"]),
    ("击退", ["特殊作用"]),
    ("胆小", ["特殊作用"]),
    # ── 产出收益 ────────────────────────────────
    ("产阳光", ["产出收益"]),
    ("产资源", ["产出收益"]),
    ("吸金", ["产出收益"]),
    # ── 元素场景 ────────────────────────────────
    ("夜行", ["元素场景"]),
    ("火", ["元素场景"]),
    ("冰", ["元素场景"]),
    ("寒冰", ["元素场景", "系列主题"]),
    ("辣椒", ["元素场景", "系列主题"]),
    ("水陆", ["元素场景"]),
    ("水生", ["元素场景"]),
    ("仅底座", ["元素场景"]),
    # ── 系列主题 ────────────────────────────────
    ("豌豆", ["系列主题"]),
    ("咖啡豆", ["系列主题"]),
    ("大蒜", ["系列主题"]),
    ("杨桃", ["系列主题"]),
    ("僵尸", ["系列主题"]),
    ("向日葵", ["系列主题"]),
    ("灯具", ["系列主题"]),
    ("玉米", ["系列主题"]),
    ("樱桃", ["系列主题"]),
    ("魔法", ["系列主题"]),
    ("土豆雷", ["系列主题"]),
    ("三叶草", ["系列主题"]),
    ("喷菇", ["系列主题"]),
    ("小喷菇", ["系列主题"]),
    ("树桩", ["系列主题"]),
    ("毁灭", ["系列主题"]),
    ("全息", ["系列主题"]),
    ("仙人掌", ["系列主题"]),
    ("忧郁", ["系列主题"]),
    ("促销", ["系列主题"]),
    ("裂荚", ["系列主题"]),
    ("西瓜", ["系列主题"]),
    ("海兵菇", ["系列主题"]),
    ("模仿者", ["系列主题"]),
    ("机器", ["系列主题"]),
    ("花瓶", ["系列主题"]),
    ("不可穿透", ["系列主题"]),
    # ── 保留的「备注」组（不生成大类，extract 会丢弃）──
    ("脚本特化", ["备注"]),
])

# 用户反馈：随机盒子不该有「辣椒」标签
DROP_TAG = {"PlantPresentBox": "辣椒"}   # 植物键 -> 要移除的标签


def split_tags(s):
    return [t for t in str(s or "").replace("，", "、").replace(",", "、").split("、") if t.strip()]


def main() -> int:
    if not XLSX.is_file():
        print("找不到表格：", XLSX)
        return 1
    if not BAK.is_file():
        shutil.copyfile(XLSX, BAK)
        print("已备份 ->", BAK.name)

    wb = load_workbook(XLSX)

    # ── 1) 标签字典：分组列改成新 6 类（可多值）
    wd = wb["标签字典"]
    header = [c.value for c in wd[1]]
    i_tag = header.index("标签")
    i_grp = header.index("分组")
    i_note = header.index("补充说明")
    i_hit = header.index("命中植物数")
    seen = set()
    for r in range(2, wd.max_row + 1):
        tag = wd.cell(r, i_tag + 1).value
        if not tag:
            continue
        tag = str(tag).strip()
        seen.add(tag)
        if tag not in NEW_GROUPS:
            print("!! 「标签字典」里的标签没有新分组：" + tag)
            return 1
        wd.cell(r, i_grp + 1).value = "、".join(NEW_GROUPS[tag])
    missing = set(NEW_GROUPS) - seen
    if missing:
        print("!! 新分组表里有、字典里没有的标签：" + "、".join(sorted(missing)))
        return 1

    # ── 2) 白卡植物标签：抽奖盒子去掉辣椒
    wp = wb["白卡植物标签"]
    hp = [c.value for c in wp[1]]
    c_name, c_key, c_tag = hp.index("植物名称") + 1, hp.index("植物键") + 1, hp.index("标签") + 1
    changed = []
    for r in range(2, wp.max_row + 1):
        key = str(wp.cell(r, c_key).value or "").strip()
        if key in DROP_TAG:
            old = wp.cell(r, c_tag).value or ""
            drop = DROP_TAG[key]
            new = [t for t in split_tags(old) if t != drop]
            wp.cell(r, c_tag).value = "、".join(new)
            changed.append((key, str(wp.cell(r, c_name).value), old, wp.cell(r, c_tag).value))
    if len(changed) != len(DROP_TAG):
        print("!! 没找到要改标签的植物：", changed)
        return 1

    # ── 3) 标签筛选：删掉被移除的那一行（该表无入链，删行不会断超链接）
    wf = wb["标签筛选"]
    hf = [c.value for c in wf[1]]
    f_name, f_tag = hf.index("植物名称") + 1, hf.index("标签") + 1
    del_rows = []
    for key, name, old, new in changed:
        kept = set(split_tags(new))
        for r in range(2, wf.max_row + 1):
            if str(wf.cell(r, f_name).value or "").strip() == name:
                t = str(wf.cell(r, f_tag).value or "").strip()
                if t and t not in kept:
                    del_rows.append((r, name, t))
    for r, name, t in sorted(del_rows, reverse=True):
        wf.delete_rows(r, 1)
        print("    「标签筛选」删除第 %d 行：%s / %s" % (r, name, t))

    # ── 4) 按章节分类：同步标签列
    wc = wb["按章节分类"]
    hc = [c.value for c in wc[1]]
    cc_key, cc_tag = hc.index("植物键") + 1, hc.index("标签") + 1
    for r in range(2, wc.max_row + 1):
        key = str(wc.cell(r, cc_key).value or "").strip()
        if key in DROP_TAG:
            tags = [t for t in split_tags(wc.cell(r, cc_tag).value) if t != DROP_TAG[key]]
            wc.cell(r, cc_tag).value = "、".join(tags)

    # ── 5) 标签字典：重算命中植物数 + 记 2.21 说明
    hit = {}
    for r in range(2, wp.max_row + 1):
        for t in split_tags(wp.cell(r, c_tag).value):
            hit[t] = hit.get(t, 0) + 1
    for r in range(2, wd.max_row + 1):
        tag = str(wd.cell(r, i_tag + 1).value or "").strip()
        if not tag:
            continue
        wd.cell(r, i_hit + 1).value = hit.get(tag, 0)
    for r in range(2, wd.max_row + 1):
        tag = str(wd.cell(r, i_tag + 1).value or "").strip()
        if tag != "辣椒":
            continue
        note = str(wd.cell(r, i_note + 1).value or "").strip()
        add = "【2.21】抽奖盒子（PlantPresentBox）为随机盒子（开盒随机变植物/僵尸），按玩家反馈去掉「辣椒」标签，命中 10 → 9。"
        wd.cell(r, i_note + 1).value = (note + " " + add).strip() if add not in note else note
    # ── 6) 数据说明：更新「标签分组」口径 + 追加本轮记录
    wn = wb["数据说明"]
    i_proj, i_desc = 1, 2
    for r in range(2, wn.max_row + 1):
        proj = str(wn.cell(r, i_proj).value or "").strip()
        if proj == "标签分组":
            wn.cell(r, i_desc).value = (
                "按「攻击方式 / 防御承伤 / 特殊作用 / 产出收益 / 元素场景 / 系列主题」六类归置；"
                "**一个标签可以同时属于多个大类**（「、」分隔）：坚果/高坚果/南瓜壳 = 防御承伤+系列主题，"
                "寒冰/辣椒 = 元素场景+系列主题，猫尾 = 攻击方式+系列主题，冰冻 = 特殊作用+元素场景。"
                "2.21.0 起：原「攻击/生产/职能/系列/属性」五类作废（原「攻击」→「攻击方式」，"
                "原「生产」→「产出收益」，原「职能」拆成「防御承伤」+「特殊作用」，原「系列」→「系列主题」，"
                "原「属性」→「元素场景」并补入寒冰/辣椒/冰冻）"
            )
        elif proj == "标签数":
            n_tags = sum(1 for r2 in range(2, wd.max_row + 1) if str(wd.cell(r2, i_tag + 1).value or "").strip())
            n_used = sum(1 for r2 in range(2, wd.max_row + 1)
                         if str(wd.cell(r2, i_tag + 1).value or "").strip() != "脚本特化")
            n_hit = sum(1 for t, c in hit.items() if c > 0)
            wn.cell(r, i_desc).value = (
                "使用中的标签 %d 个（「标签字典」共 %d 条定义，其中「脚本特化」1 条为备注组）；"
                "本版白卡池里有命中的标签 %d 个" % (n_used, n_tags, n_hit)
            )
    extra = [
        ("2.21.0 更新", "分类体系重排（植物标签数据除抽奖盒子外零改动）：①5 大类 → 6 大类，"
                     "允许一个标签归属多个大类；②「标签字典」B 列全部按新类重写并重算命中植物数；"
                     "③抽奖盒子（PlantPresentBox）按玩家反馈去掉「辣椒」标签（随机盒子不是辣椒类），"
                     "同步「白卡植物标签」「标签筛选」「按章节分类」三处；④Mod 新增「按拼音首字母排序」选项"
                     "（标签拼音见 tools/tag_pinyin.py，烘焙进 WhiteCardCategoriesTable.PinyinLines）"),
        ("2.21.0 大类对照", "攻击 → 攻击方式；生产 → 产出收益；职能 → 防御承伤 + 特殊作用"
                        "（坚果/高坚果/南瓜壳/保护伞/花盆/莲叶/地刺/反击 → 防御承伤；"
                        "冰冻/魅惑/吹飞/击退/缠绕/磁力/胆小/地雷/窝瓜/大嘴花/墓吞/火炬/成长/治愈 → 特殊作用）；"
                        "系列 → 系列主题；属性 → 元素场景（并补入 寒冰、辣椒、冰冻）"),
        ("2.21.0 多归属", "跨两个大类的标签共 7 个：坚果、高坚果、南瓜壳（防御承伤+系列主题）、"
                       "寒冰、辣椒（元素场景+系列主题）、猫尾（攻击方式+系列主题）、"
                       "冰冻（特殊作用+元素场景）。其余标签仍只归一个大类"),
    ]
    row = wn.max_row + 1
    for proj, desc in extra:
        wn.cell(row, i_proj).value = proj
        wn.cell(row, i_desc).value = desc
        row += 1

    wb.save(XLSX)
    print("\n已保存:", XLSX, XLSX.stat().st_size, "B")
    for g in GROUP_ORDER:
        tags = [t for t, gs in NEW_GROUPS.items() if g in gs]
        print("  %s (%d)：%s" % (g, len(tags), "、".join(tags)))
    print("\n改标签的植物：")
    for key, name, old, new in changed:
        print("  %s %s：%s -> %s" % (key, name, old, new))
    print("\n按标签命中数（前 10）：", sorted(hit.items(), key=lambda kv: -kv[1])[:10])
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
