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
    ziyi_lookup      查一個字的三層位置
    ziyi_trajectory  把一段話讀成坐標軌跡
    ziyi_axis        查某條軸的完整刻度
    ziyi_phase       查某相的所有軸字
    ziyi_radical     查某部首下的所有字
    ziyi_stats       全局統計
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
    """查一個漢字的三層位置。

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
    out = [f"【{char}】"]
    if c.kind:
        out.append(f"類型：{c.kind}" + (f"｜六書：{c.liushu}" if c.liushu else ""))
    if c.benyi:
        out.append(f"本義：{c.benyi}")
    g = c.grid()
    out.append(f"格位：{g[0]}·{g[1]}" if g else "格位：—")
    r = c.radical()
    out.append(f"分野：{'/'.join(r)} 部" if r else "分野：—")
    if c.axis:
        for a in c.axis:
            out.append(f"座標：{a}")
    else:
        out.append("座標：—")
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
        out.append(f"  {a.coord:>4}  {c.char}  {a.phase or '－'}")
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
def ziyi_stats() -> str:
    """全局統計：三層覆蓋情況"""
    return json.dumps(MAP.stats, ensure_ascii=False, indent=2)


if __name__ == "__main__":
    mcp.run()
