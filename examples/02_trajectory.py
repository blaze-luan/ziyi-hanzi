# -*- coding: utf-8 -*-
"""範例二：讀軌跡 —— 把一段話讀成世界坐標系上的一條線

這是「能力投射」的落點。
一段安排，本質上是一組坐標：什麼時候、在哪裡、多少。
"""
import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src"))

from ziyi import HanziMap, trajectory

m = HanziMap()

CASES = [
    ("四時閉環", "春生夏長秋收冬藏"),
    ("一日之行", "朝而起晝而作夕而息夜而寐"),
    ("空間方位", "東邊有樹西邊有井南面是山北面是河中間是路"),
    ("日常安排", "今天下午三點開會請準時到"),
    ("爻辭消歧", "初九潛龍勿用九二見龍在田"),
    ("抽象論道", "道可道非常道名可名非常名"),
]

for name, text in CASES:
    print(f"── {name} " + "─" * 40)
    print(trajectory(text, m=m).show())
    print()

# 結構化輸出
t = trajectory("春生夏長秋收冬藏", m=m)
import json
print("── 結構化輸出 " + "─" * 36)
print(json.dumps(t.as_dict(), ensure_ascii=False, indent=2))
