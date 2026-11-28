# -*- coding: utf-8 -*-
"""核心數據層：載入、查詢、三層結構"""
import json
import os
from dataclasses import dataclass, field
from typing import Optional

_HERE = os.path.dirname(os.path.abspath(__file__))
_DEFAULT_DATA = os.path.normpath(os.path.join(_HERE, "..", "..", "data"))


@dataclass
class AxisPos:
    """軸上的一個位置"""
    axis: str            # 時 / 空 / 序 / 量 / 極
    branch: str          # 天干 / 地支 / 季節 / 時段 / 方位 / 次第 / 數 / 度量 / 極性
    coord: str           # 座標值
    coord_num: Optional[int] = None
    phase: Optional[str] = None    # 生 / 住 / 異 / 滅 / 中
    basis: Optional[str] = None
    src: Optional[str] = None

    def __str__(self):
        p = self.phase or "－"
        return f"{self.axis}軸·{self.branch} {self.coord}（{p}）"


@dataclass
class Char:
    """一個字的完整三層位置"""
    char: str
    kind: Optional[str] = None          # duzi / compose
    liushu: Optional[str] = None        # 六書
    stage: Optional[str] = None         # 字體階段
    benyi: Optional[str] = None         # 本義
    grid_hex: Optional[str] = None      # 256 碼
    grid_name: Optional[str] = None
    parts: Optional[str] = None
    compose_gloss: Optional[str] = None
    radicals: list = field(default_factory=list)
    concept_pos: list = field(default_factory=list)
    axis: list = field(default_factory=list)

    # ── 三層 ──
    def grid(self):
        """格位層：問「這是什麼」→ (hex, name)"""
        return (self.grid_hex, self.grid_name) if self.grid_hex else None

    def radical(self):
        """分野層：問「它屬於哪一類」→ [部首字]"""
        return self.radicals or None

    def position(self, axis: Optional[str] = None):
        """座標層：問「它站在哪裡」→ [AxisPos] 或單一 AxisPos"""
        if not self.axis:
            return None
        if axis:
            hit = [a for a in self.axis if a.axis == axis]
            return hit[0] if hit else None
        return self.axis[0] if len(self.axis) == 1 else self.axis

    def phase(self):
        """相：生 / 住 / 異 / 滅 / 中"""
        for a in self.axis:
            if a.phase:
                return a.phase
        return None

    def layers(self):
        """三層齊備情況"""
        return {
            "grid": self.grid() is not None,
            "radical": bool(self.radicals),
            "axis": bool(self.axis),
        }

    def __str__(self):
        bits = [self.char]
        if self.grid_hex:
            bits.append(f"格位 {self.grid_hex}·{self.grid_name}")
        if self.radicals:
            bits.append(f"屬 {'/'.join(self.radicals)} 部")
        if self.axis:
            bits.append("軸 " + "；".join(str(a) for a in self.axis))
        return " | ".join(bits)


class HanziMap:
    """字易三層地圖

    >>> m = HanziMap()
    >>> m.get("春")
    >>> m.axis("春").phase
    '生'
    >>> m.radical("春")
    ['日']
    """

    def __init__(self, data_dir: Optional[str] = None):
        self.data_dir = data_dir or _DEFAULT_DATA
        self._chars = {}
        self._bushou = []
        self._axis_flat = {}
        self.stats = {}
        self._load()

    def _load(self):
        p = os.path.join(self.data_dir, "chars.jsonl")
        with open(p, encoding="utf-8") as f:
            for line in f:
                d = json.loads(line)
                c = Char(
                    char=d["char"], kind=d.get("kind"), liushu=d.get("liushu"),
                    stage=d.get("stage"), benyi=d.get("benyi"),
                    grid_hex=d.get("grid_hex"), grid_name=d.get("grid_name"),
                    parts=d.get("parts"), compose_gloss=d.get("compose_gloss"),
                    radicals=d.get("radicals") or [],
                    concept_pos=d.get("concept_pos") or [],
                )
                c.axis = [AxisPos(**a) for a in (d.get("axis") or [])]
                self._chars[c.char] = c

        for name in ("bushou", "axis", "stats"):
            fp = os.path.join(self.data_dir, f"{name}.json")
            if os.path.exists(fp):
                setattr(self, f"_{name}", json.load(open(fp, encoding="utf-8")))

    # ── 基本查詢 ──
    def __len__(self):
        return len(self._chars)

    def __contains__(self, ch):
        return ch in self._chars

    def get(self, ch: str) -> Optional[Char]:
        return self._chars.get(ch)

    def grid(self, ch: str):
        c = self._chars.get(ch)
        return c.grid() if c else None

    def radical(self, ch: str):
        c = self._chars.get(ch)
        return c.radical() if c else None

    def axis(self, ch: str, axis: Optional[str] = None):
        c = self._chars.get(ch)
        return c.position(axis) if c else None

    def phase(self, ch: str):
        c = self._chars.get(ch)
        return c.phase() if c else None

    # ── 反查 ──
    def by_phase(self, phase: str):
        """查某一相的所有軸字"""
        return [c.char for c in self._chars.values()
                if any(a.phase == phase for a in c.axis)]

    def by_axis(self, axis: str):
        """查某條軸上的所有字，按座標排序"""
        hit = [(c, a) for c in self._chars.values()
               for a in c.axis if a.axis == axis]
        hit.sort(key=lambda x: (x[1].branch, x[1].coord_num if x[1].coord_num is not None else 999))
        return hit

    def by_radical(self, rad: str):
        """查屬於某部首的所有字"""
        return [c.char for c in self._chars.values() if rad in c.radicals]

    def radicals(self):
        """78 部清單"""
        return self._bushou

    def axis_table(self):
        """四軸全表（按軸/分支分組）"""
        return self._axis_flat
