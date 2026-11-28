# -*- coding: utf-8 -*-
"""字易 · MCP Server

讓任何 AI 一鍵接入漢字三層坐標系。

安裝：
    pip install "mcp[cli]" ziyi-hanzi

配置（Claude Desktop / Cursor / 任何 MCP 客戶端）：
    {
      "mcpServers": {
        "ziyi": {
          "command": "python",
          "args": ["-m", "ziyi_mcp.server"]
        }
      }
    }

工具：
    ziyi_lookup      查一個字的完整記錄（36 字段）
    ziyi_trajectory  把一段話讀成坐標軌跡
    ziyi_axis        查某條軸的完整刻度
    ziyi_phase       查某相的所有軸字
    ziyi_radical     查某部首下的所有字
    ziyi_field       查某個 78 部語義分野下的所有字
    ziyi_stroke      按筆畫查（可限定部首）
    ziyi_search      在本義／說文／釋義裡全文檢索
    ziyi_layer       查某一層的所有字
    ziyi_stats       全局統計
    ziyi_coverage    各字段覆蓋率
"""
import json
import os
import sys

# 允許直接運行（不裝包時）
_here = os.path.dirname(os.path.abspath(__file__))
for p in (os.path.join(_here, "..", "src"), os.path.join(_here, "..")):
    if os.path.isdir(p) and p not in sys.path:
        sys.path.insert(0, p)

try:
    from mcp.server.fastmcp import FastMCP
except ImportError:
    print("需要 mcp 套件：pip install 'mcp[cli]'", file=sys.stderr)
    raise

from ziyi.map import HanziMap
from ziyi.trajectory import trajectory

mcp = FastMCP("ziyi-hanzi-map")
MAP = HanziMap()


@mcp.tool()
def ziyi_lookup(char: str) -> str:
    """查一個漢字的完整記錄。

    三層分別回答三個問題：
      格位（256 碼）—— 這是什麼
      分野（78 部）—— 它屬於哪一類
      座標（四軸）—— 它站在哪裡

    Args:
        char: 單個漢字，如「春」
    """
    c = MAP.get(char)
    if not c:
        return f"「{char}」未收錄（本庫共 {len(MAP)} 字）"
    out = [f"【{char}】" + (f"　{c.py}" if c.py else "")]
    if c.kind or c.liushu or c.stage:
        bits = []
        if c.kind:
            bits.append({"duzi": "獨體", "compose": "合體"}.get(c.kind, c.kind))
        if c.liushu:
            bits.append(f"六書 {c.liushu}")
        if c.stage:
            bits.append(c.stage)
        out.append("構形：" + "　".join(bits))
    if c.stroke:
        out.append(f"筆畫：{c.stroke}")
    if c.rad:
        out.append(f"部首：{c.rad}" + (f"（{'+'.join(c.rad_all)}）" if len(c.rad_all) > 1 else ""))
    if c.parts:
        out.append(f"部件：{c.parts}")
    if c.benyi:
        out.append(f"本義：{c.benyi}")
    if c.defn and c.defn != c.benyi:
        out.append(f"釋義：{c.defn}")
    if c.shuowen:
        out.append(f"說文：{c.shuowen}")
    g = c.grid_pos()
    out.append(f"格位：{g[0]}" + (f"·{g[1]}" if g and g[1] else "") if g else "格位：—")
    out.append(f"分野：{'／'.join(c.fields())} 部" if c.field else "分野：—")
    if c.axis:
        for a in c.axis:
            out.append(f"座標：{a}")
    else:
        out.append("座標：—")
    if c.simp or c.trad:
        out.append("簡繁：" + "　".join(
            x for x in (f"簡 {c.simp}" if c.simp else "",
                        f"繁 {c.trad}" if c.trad else "",
                        f"分野繼承自 {c.field_via}" if c.field_via else "") if x))
    lay = c.layers()
    out.append(f"三層齊備：{sum(lay.values())}/3")
    return "\n".join(out)


@mcp.tool()
def ziyi_trajectory(text: str, disambiguate: bool = True) -> str:
    """把一段文字讀成世界坐標系上的一條線。

    這是本庫的核心用法：不是查字，是查「這段話裡世界怎麼走」。
    適合分析時間、方位、數量、次序的敘述。

    Args:
        text: 待分析的文字，如「春生夏長秋收冬藏」
        disambiguate: 是否消歧（如「初九」的「九」是爻位不是數量）
    """
    t = trajectory(text, m=MAP, disambiguate=disambiguate)
    return t.show()


@mcp.tool()
def ziyi_axis(axis: str) -> str:
    """查某條軸的完整刻度。

    Args:
        axis: 軸名 —— 時 / 空 / 序 / 量 / 極
    """
    rows = MAP.by_axis(axis)
    if not rows:
        return f"沒有「{axis}」軸。可用：時、空、序、量、極"
    out, cur = [], None
    for c, a in rows:
        if a.branch != cur:
            cur = a.branch
            out.append(f"\n【{a.axis}·{cur}】")
        out.append(f"  {a.coord:>4}  {c.ch}  {a.phase or '－'}")
    return "\n".join(out)


@mcp.tool()
def ziyi_phase(phase: str) -> str:
    """查某一相的所有軸字。

    生住異滅是同一條脈搏的四個階段，四軸都是它的探頭。

    Args:
        phase: 生 / 住 / 異 / 滅 / 中
    """
    chars = MAP.by_phase(phase)
    if not chars:
        return f"沒有「{phase}」相。可用：生、住、異、滅、中"
    return f"{phase}：{len(chars)} 字\n" + " ".join(chars)


@mcp.tool()
def ziyi_radical(radical: str) -> str:
    """查某部首下的所有字。

    Args:
        radical: 部首字，如「日」「水」
    """
    chars = MAP.by_radical(radical)
    if not chars:
        return f"「{radical}」部無字或不存在"
    return f"{radical} 部：{len(chars)} 字\n" + "".join(chars)


@mcp.tool()
def ziyi_field(field: str) -> str:
    """查某個 78 部語義分野下的所有字。

    分野與部首不同：部首是字形歸類，分野是語義歸類。
    一個字可以屬於多個分野，一個分野也可以跨多個部首。

    Args:
        field: 分野部字，如「水」「木」「心」
    """
    chars = MAP.by_field(field)
    if not chars:
        return f"「{field}」分野無字或不存在"
    return f"{field} 分野：{len(chars)} 字\n" + "".join(chars)


@mcp.tool()
def ziyi_stroke(stroke: int, radical: str = "") -> str:
    """按筆畫查字，可選限定部首。

    Args:
        stroke: 筆畫數，如 15
        radical: 部首字（可選），如「木」
    """
    chars = MAP.by_stroke(stroke, radical or None)
    tag = f"{stroke} 畫" + (f"·{radical} 部" if radical else "")
    return f"{tag}：{len(chars)} 字\n" + "".join(chars)


@mcp.tool()
def ziyi_search(keyword: str) -> str:
    """在本義／說文／釋義／構意裡全文檢索（子串匹配）。

    Args:
        keyword: 檢索詞，如「水」
    """
    chars = MAP.search(keyword)
    return f"含「{keyword}」：{len(chars)} 字\n" + "".join(chars)


@mcp.tool()
def ziyi_layer(layer: str) -> str:
    """查某一層的所有字。

    Args:
        layer: 天-規律層 / 天-認知層 / 地-應用層 / 地-體用層
    """
    chars = MAP.by_layer(layer)
    if not chars:
        return f"「{layer}」層無字。可用：天-規律層、天-認知層、地-應用層、地-體用層"
    head = "".join(chars[:120]) + ("…" if len(chars) > 120 else "")
    return f"{layer}：{len(chars)} 字\n{head}"


@mcp.tool()
def ziyi_stats() -> str:
    """全局統計：三層覆蓋情況"""
    return json.dumps(MAP.stats, ensure_ascii=False, indent=2)


@mcp.tool()
def ziyi_coverage() -> str:
    """各字段覆蓋率（字段名、字數、百分比）"""
    cov = MAP.coverage()
    lines = [f"{k:<12} {v:>6}  {p:>5.1f}%" for k, (v, p) in cov.items()]
    return f"後端：{MAP.backend}　收字：{len(MAP)}\n" + "\n".join(lines)


if __name__ == "__main__":
    mcp.run()
