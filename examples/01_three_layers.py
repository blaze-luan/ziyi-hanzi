# -*- coding: utf-8 -*-
"""範例一：三層查詢

一個字的完整位置，要問三句話：
    格位 —— 這是什麼
    分野 —— 它屬於哪一類
    座標 —— 它站在哪裡
"""
import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src"))

from ziyi import HanziMap

m = HanziMap()
print(f"載入 {len(m)} 字\n")

for ch in "子春不日":
    c = m.get(ch)
    if not c:
        print(f"【{ch}】未收錄\n")
        continue
    print(f"【{ch}】")
    print(f"  格位　{c.grid() or '—'}")
    print(f"  分野　{c.radical() or '—'}")
    print(f"  座標　{c.axis or '—'}")
    print(f"  三層　{sum(c.layers().values())}/3\n")

# 反查
print("「生」相的字：", " ".join(m.by_phase("生")))
print("「滅」相的字：", " ".join(m.by_phase("滅")))
print("日部字數：", len(m.by_radical("日")))
