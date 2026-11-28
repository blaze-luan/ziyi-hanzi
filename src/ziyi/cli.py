# -*- coding: utf-8 -*-
"""命令行入口

    ziyi 春                      查一個字
    ziyi lookup 春
    ziyi traj "春生夏長秋收冬藏"   讀軌跡
    ziyi axis 時                 某條軸全表
    ziyi phase 生                某相的所有軸字
    ziyi radical 日              某部所有字
    ziyi stats                   全局統計
"""
import json
import sys

from .map import HanziMap
from .trajectory import trajectory


def _fmt_char(c):
    out = [f"【{c.char}】"]
    if c.kind:
        out.append(f"  類型　{c.kind}" + (f"　六書 {c.liushu}" if c.liushu else ""))
    if c.benyi:
        out.append(f"  本義　{c.benyi}")
    g = c.grid()
    if g:
        out.append(f"  格位　{g[0]}·{g[1]}")
    else:
        out.append("  格位　—")
    r = c.radical()
    out.append(f"  分野　{'/'.join(r) + ' 部' if r else '—'}")
    if c.axis:
        for a in c.axis:
            out.append(f"  座標　{a}")
    else:
        out.append("  座標　—")
    lay = c.layers()
    n = sum(lay.values())
    out.append(f"  三層　{n}/3 齊備")
    return "\n".join(out)


def main(argv=None):
    argv = argv or sys.argv[1:]
    if not argv:
        print(__doc__)
        return 0

    cmd = argv[0]
    m = HanziMap()

    if cmd in ("stats", "-s"):
        print(json.dumps(m.stats, ensure_ascii=False, indent=2))
        return 0

    if cmd in ("lookup", "get") and len(argv) > 1:
        for ch in argv[1]:
            c = m.get(ch)
            print(_fmt_char(c) if c else f"【{ch}】未收錄")
            print()
        return 0

    if cmd == "traj" and len(argv) > 1:
        t = trajectory(argv[1], m=m)
        print(t.show())
        return 0

    if cmd == "axis" and len(argv) > 1:
        rows = m.by_axis(argv[1])
        if not rows:
            print(f"沒有 {argv[1]} 軸")
            return 1
        cur = None
        for c, a in rows:
            if a.branch != cur:
                cur = a.branch
                print(f"\n【{a.axis}·{cur}】")
            print(f"  {a.coord:>4}  {c.char}  {a.phase or '－'}")
        return 0

    if cmd == "phase" and len(argv) > 1:
        chars = m.by_phase(argv[1])
        print(f"{argv[1]}：{len(chars)} 字")
        print("  " + " ".join(chars))
        return 0

    if cmd == "radical" and len(argv) > 1:
        chars = m.by_radical(argv[1])
        print(f"{argv[1]} 部：{len(chars)} 字")
        print("  " + "".join(chars))
        return 0

    # 單字速查：ziyi 春
    if len(cmd) == 1 and cmd in m:
        print(_fmt_char(m.get(cmd)))
        return 0

    print(__doc__)
    return 0


if __name__ == "__main__":
    sys.exit(main())
