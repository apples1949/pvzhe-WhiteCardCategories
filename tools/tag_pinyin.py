# -*- coding: utf-8 -*-
"""《白卡植物标签表》里每个标签的拼音（无声调、全小写）。

用途：`gen_whitecard_table.py` 把这张表烘焙成 C# 的 `PinyinLines`，
运行时「按拼音首字母排序」选项就按这些字符串做序（A→Z）。

为什么手写而不是用 pypinyin：
  1. 本机/构建机不一定装得上 pypinyin（离线、无网都能构建）；
  2. 标签是**封闭集合**（几十个），手写一次即可，排序结果永久确定，
     不会因为拼音库版本变化导致同一版本包在不同机器上排序不同。

新增标签时**必须**在这里补一条，否则 `gen_whitecard_table.py` 会报错退出
（避免新标签悄悄排到末尾）。
"""

# 标签 → 拼音（多音字按标签里的实际读音取，如「大蒜」dàsàn、「薄荷」无）
TAG_PINYIN = {
    # ── 攻击方式 ────────────────────────────────
    "一次性": "yicixing",
    "射击": "sheji",
    "近战": "jinzhan",
    "投抛": "toupao",
    "穿透": "chuantou",
    "猫尾": "maowei",
    "发射": "fashe",
    "弹幕": "danmu",
    "滚动攻击": "gundonggongji",
    "后向弹道": "houxiangdandao",
    "滚动弹道": "gundongdandao",
    # ── 防御承伤 ────────────────────────────────
    "坚果": "jianguo",
    "高坚果": "gaojianguo",
    "南瓜壳": "nanguake",
    "保护伞": "baohusan",
    "花盆": "huapen",
    "莲叶": "lianye",
    "地刺": "dici",
    "反击": "fanji",
    # ── 特殊作用 ────────────────────────────────
    "冰冻": "bingdong",
    "魅惑": "meihuo",
    "吹飞": "chuifei",
    "击退": "jitui",
    "缠绕": "chanrao",
    "磁力": "cili",
    "胆小": "danxiao",
    "地雷": "dilei",
    "窝瓜": "wogua",
    "大嘴花": "dazuihua",
    "墓吞": "mutun",
    "火炬": "huoju",
    "成长": "chengzhang",
    "治愈": "zhiyu",
    # ── 产出收益 ────────────────────────────────
    "产阳光": "chanyangguang",
    "产资源": "chanziyuan",
    "吸金": "xijin",
    # ── 元素场景 ────────────────────────────────
    "火": "huo",
    "冰": "bing",
    "寒冰": "hanbing",
    "辣椒": "lajiao",
    "夜行": "yexing",
    "水陆": "shuilu",
    "水生": "shuisheng",
    "仅底座": "jindizuo",
    # ── 系列主题 ────────────────────────────────
    "豌豆": "wandou",
    "咖啡豆": "kafeidou",
    "大蒜": "dasuan",
    "杨桃": "yangtao",
    "僵尸": "jiangshi",
    "向日葵": "xiangrikui",
    "灯具": "dengju",
    "玉米": "yumi",
    "樱桃": "yingtao",
    "魔法": "mofa",
    "土豆雷": "tudoulei",
    "三叶草": "sanyecao",
    "喷菇": "pengu",
    "小喷菇": "xiaopenggu",
    "树桩": "shuzhuang",
    "毁灭": "huimie",
    "全息": "quanxi",
    "仙人掌": "xianrenzhang",
    "忧郁": "youyu",
    "促销": "cuxiao",
    "裂荚": "liejia",
    "西瓜": "xigua",
    "海兵菇": "haibinggu",
    "模仿者": "mofangzhe",
    "机器": "jiqi",
    "花瓶": "huaping",
    "不可穿透": "bukechuantou",
    # ── 兜底标签（运行时自动识别仍判不出时用）──────
    "其他": "qita",
    # ── 「标签字典」里保留但白卡池 0 命中的定义 ────
    "脚本特化": "jiaobentehua",
}
