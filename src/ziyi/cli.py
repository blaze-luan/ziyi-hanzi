# -*- coding: utf-8 -*-
"""命令行入口

    ziyi 春                        查一個字
    ziyi lookup 春                 同上
    ziyi traj "春生夏長秋收冬藏"    讀軌跡
    ziyi axis 時                   某條軸全表
    ziyi phase 生                  某相的所有軸字
    ziyi radical 木                某部首所有字
    ziyi field 水                  某個 78 部分野的所有字
    ziyi stroke 15 木              15 畫且屬木部的字
    ziyi search 水                 系統義／說文／現代義全文檢索
    ziyi layer 天-規律層            某層所有字
    ziyi stats                     全局統計
    ziyi cov                       各字段覆蓋率
"""
import json
import sys

from .map import HanziMap
from .trajectory import trajectory


def _fmt_char(c):
    out = [f"【{c.ch}】" + (f"  {c.py}" if c.py else "")]
    line = []
    if c.stroke:
        line.append(f"{c.stroke} 畫")
    if c.rad:
        line.append(f"部首 {c.rad}" + (f"（{'+'.join(c.rad_all)}）" if len(c.rad_all) > 1 else ""))
    if c.cj_class:
        line.append(f"倉頡字形 {c.cj_class}")
    if line:
        out.append("  " + "　".join(line))

    if c.kind or c.liushu or c.stage:
        bits = []
        if c.kind:
            bits.append({"duzi": "獨體", "compose": "合體"}.get(c.kind, c.kind))
        if c.liushu:
            bits.append(f"六書 {c.liushu}")
        if c.stage:
            bits.append(c.stage)
        out.append("  構形　" + "　".join(bits))

    if c.parts:
        out.append(f"  部件　{c.parts}")

    if c.layer or c.cat:
        out.append("  分類　" + "　".join(x for x in (c.layer, c.cat) if x))

    if c.benyi:
        out.append(f"  系統義　{c.benyi}")
    if c.benyi_sw:
        out.append(f"  說文本義　{c.benyi_sw}")
    if c.mod_def:
        for i, sd in enumerate(c.mod_def):
            pos = (sd.get("pos") or "").strip()
            body = (sd.get("def") or "").strip()
            line = f"{pos}·{body}" if pos else body
            out.append(("  現代義　" if i == 0 else "　　　　　") + line)
    if c.defn and c.defn != c.benyi:
        out.append(f"  英文　{c.defn}")
    if c.shuowen:
        sw = c.shuowen if len(c.shuowen) <= 80 else c.shuowen[:80] + "…"
        out.append(f"  說文　{sw}")

    g = c.grid_pos()
    if g:
        out.append(f"  格位　{g[0]}" + (f"·{g[1]}" if g[1] else ""))
    else:
        out.append("  格位　—")

    if c.field:
        out.append("  分野　" + "／".join(f.char for f in c.field))

    if c.axis:
        for a in c.axis:
            out.append(f"  座標　{a}")
    else:
        out.append("  座標　—")

    if c.simp or c.trad:
        st = []
        if c.simp:
            st.append(f"簡 {c.simp}")
        if c.trad:
            st.append(f"繁 {c.trad}")
        if c.field_via:
            st.append(f"分野繼承自 {c.field_via}")
        out.append("  簡繁　" + "　".join(st))

    lay = c.layers()
    out.append(f"  三層　{sum(lay.values())}/3 齊備")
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
        print(f"\n後端：{m.backend}　收字：{len(m)}")
        return 0

    if cmd == "cov":
        for k, (v, p) in m.coverage().items():
            print(f"  {k:<12} {v:>6}  {p:>5.1f}%")
        return 0

    if cmd in ("lookup", "get") and len(argv) > 1:
        for ch in argv[1]:
            c = m.get(ch)
            print(_fmt_char(c) if c else f"【{ch}】未收錄")
            print()
        return 0

    if cmd == "traj" and len(argv) > 1:
        print(trajectory(argv[1], m=m).show())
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
            print(f"  {a.coord:>4}  {c.ch}  {a.phase or '－'}")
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

    if cmd == "field" and len(argv) > 1:
        chars = m.by_field(argv[1])
        print(f"{argv[1]} 分野：{len(chars)} 字")
        print("  " + "".join(chars))
        return 0

    if cmd == "stroke" and len(argv) > 1:
        n = int(argv[1])
        rad = argv[2] if len(argv) > 2 else None
        chars = m.by_stroke(n, rad)
        tag = f"{n} 畫" + (f"·{rad} 部" if rad else "")
        print(f"{tag}：{len(chars)} 字")
        print("  " + "".join(chars))
        return 0

    if cmd == "search" and len(argv) > 1:
        chars = m.search(argv[1])
        print(f"含「{argv[1]}」：{len(chars)} 字")
        print("  " + "".join(chars))
        return 0

    if cmd == "layer" and len(argv) > 1:
        chars = m.by_layer(argv[1])
        print(f"{argv[1]}：{len(chars)} 字")
        print("  " + "".join(chars[:120]) + ("…" if len(chars) > 120 else ""))
        return 0

    # 單字速查：ziyi 春
    if len(cmd) == 1 and cmd in m:
        print(_fmt_char(m.get(cmd)))
        return 0

    print(__doc__)
    return 0


if __name__ == "__main__":
    sys.exit(main())
