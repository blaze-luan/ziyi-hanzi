# -*- coding: utf-8 -*-
"""軌跡層：把一段話讀成世界坐標系上的一條線

這才是「能力投射」的落點——
硅靈要行動，必須先知道「什麼時候、在哪裡、多少」。
這些全是坐標。一段安排，本質上是一組坐標。

難點不在於找字，在於消歧：
「初九潛龍勿用」裡的「九」是爻位，不是數量。
不消歧，軌跡就是假的。
"""
import re
from dataclasses import dataclass, field
from typing import List, Optional

from .map import HanziMap, AxisPos


# ── 消歧規則 ──
# 爻辭：初九、九二、上六、六三 —— 兩個字連寫時都不作獨立坐標
_YAO_RE = re.compile(r"[初二三四五上][九六]|[九六][初二三四五]")

# 干支連寫：甲子、乙丑 —— 保持各自獨立，不消歧
# 序數連寫：第一、第二 —— 「第」不是軸字，無需處理


@dataclass
class Step:
    """軌跡上的一步"""
    i: int                    # 在原文字串中的位置
    char: str
    axis: str
    branch: str
    coord: str
    phase: Optional[str] = None
    note: Optional[str] = None      # 消歧標記

    def __str__(self):
        p = self.phase or "－"
        tail = f"  [{self.note}]" if self.note else ""
        return f"{self.char} → {self.axis}·{self.branch} {self.coord}（{p}）{tail}"

    def as_dict(self):
        return {"i": self.i, "char": self.char, "axis": self.axis,
                "branch": self.branch, "coord": self.coord,
                "phase": self.phase, "note": self.note}


@dataclass
class Trajectory:
    """一段話的坐標軌跡"""
    text: str
    steps: List[Step] = field(default_factory=list)
    coverage: float = 0.0
    skipped: List[Step] = field(default_factory=list)   # 被消歧排除的

    # ── 視圖 ──
    def by_axis(self) -> dict:
        """按軸分組"""
        out = {}
        for s in self.steps:
            out.setdefault(s.axis, []).append(s)
        return out

    def phase_flow(self) -> List[str]:
        """相序：這段話裡世界怎麼走"""
        return [s.phase for s in self.steps if s.phase]

    def is_cycle(self) -> bool:
        """是否構成完整的生住異滅閉環"""
        flow = self.phase_flow()
        need = ["生", "住", "異", "滅"]
        return all(x in flow for x in need) and \
            [x for x in flow if x in need][:4] == need

    def chars(self) -> str:
        return "".join(s.char for s in self.steps)

    def show(self) -> str:
        lines = [f"原文：{self.text}",
                 f"字數 {len(self.text)}　命中 {len(self.steps)}　"
                 f"覆蓋 {self.coverage:.1%}"]
        if self.steps:
            lines.append("軌跡：" + self.chars())
        for ax, ss in self.by_axis().items():
            lines.append(f"  【{ax}軸】" + " ".join(f"{s.char}({s.phase or '－'})" for s in ss))
        if self.skipped:
            lines.append("  消歧排除：" + " ".join(f"{s.char}[{s.note}]" for s in self.skipped))
        if self.is_cycle():
            lines.append("  ✓ 構成完整生住異滅閉環")
        return "\n".join(lines)

    def as_dict(self):
        return {
            "text": self.text,
            "steps": [s.as_dict() for s in self.steps],
            "coverage": round(self.coverage, 4),
            "by_axis": {k: [s.as_dict() for s in v] for k, v in self.by_axis().items()},
            "phase_flow": self.phase_flow(),
            "is_cycle": self.is_cycle(),
            "skipped": [s.as_dict() for s in self.skipped],
        }


def _yao_spans(text: str):
    """找出爻辭模式的字位，返回索引集合"""
    spans = set()
    for m in _YAO_RE.finditer(text):
        spans.update(range(m.start(), m.end()))
    return spans


def trajectory(text: str, m: Optional[HanziMap] = None,
               disambiguate: bool = True,
               skip_axes: Optional[List[str]] = None) -> Trajectory:
    """把一段文字讀成坐標軌跡

    Args:
        text: 待讀文字
        m: HanziMap 實例（不傳則新建，建議複用）
        disambiguate: 是否啟用消歧（爻辭模式等）
        skip_axes: 要忽略的軸，如 ["量"] 表示不映射數量字

    Returns:
        Trajectory
    """
    m = m or HanziMap()
    yao = _yao_spans(text) if disambiguate else set()
    skip_axes = set(skip_axes or [])

    steps, skipped = [], []
    for i, ch in enumerate(text):
        c = m.get(ch)
        if not c or not c.axis:
            continue
        pos = c.axis[0]           # 一字多軸時取首軸
        st = Step(i=i, char=ch, axis=pos.axis, branch=pos.branch,
                  coord=pos.coord, phase=pos.phase)

        if i in yao:
            st.note = "爻位，非數量"
            skipped.append(st)
            continue
        if pos.axis in skip_axes:
            st.note = f"{pos.axis}軸已排除"
            skipped.append(st)
            continue
        steps.append(st)

    cov = len(steps) / len(text) if text else 0.0
    return Trajectory(text=text, steps=steps, coverage=cov, skipped=skipped)
