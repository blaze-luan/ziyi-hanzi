# -*- coding: utf-8 -*-
"""核心數據層：載入、查詢、三層結構

數據源有兩種，自動選擇：
  ziyi.db（SQLite，推薦）—— 關係庫，一次全讀進內存，之後查詢零 IO
  chars.jsonl（JSONL）—— 分發格式，沒有 db 時回落

兩者字段語義完全一致，切換無感。
"""
import json
import os
import sqlite3
from collections import defaultdict
from dataclasses import dataclass
from dataclasses import field as _field
from typing import Optional

_HERE = os.path.dirname(os.path.abspath(__file__))
_DEFAULT_DATA = os.path.normpath(os.path.join(_HERE, "..", "..", "data"))


# ── 子結構 ──

@dataclass
class AxisPos:
    """軸上的一個位置"""
    axis: str                        # 時 / 空 / 序 / 量 / 極
    branch: str                      # 天干 / 地支 / 季節 / 時段 / 方位 / 次第 / 數 / 度量 / 極性
    coord: str                       # 座標值
    coord_num: Optional[int] = None
    phase: Optional[str] = None      # 生 / 住 / 異 / 滅 / 中
    basis: Optional[str] = None
    src: Optional[str] = None

    def __str__(self):
        return f"{self.axis}軸·{self.branch} {self.coord}（{self.phase or '－'}）"


@dataclass
class FieldTag:
    """78 部語義分野"""
    char: str                        # 部字
    pos: Optional[int] = None
    head: bool = False

    def __str__(self):
        return self.char + ("*" if self.head else "")


@dataclass
class ConceptPos:
    """精確格位"""
    unit_id: str
    group: Optional[str] = None
    hex: Optional[str] = None
    sub: Optional[str] = None
    weight: Optional[float] = None
    primary: bool = False
    basis: Optional[str] = None
    src: Optional[str] = None

    def __str__(self):
        return f"{self.unit_id}" + (f"·{self.hex}" if self.hex else "")


# ── 主體 ──

@dataclass
class Char:
    """一個字的完整記錄（36 字段，含四個多值結構）"""
    ch: str

    # 來源與讀音
    src: Optional[str] = None            # gene / both / meta / gb
    py: Optional[str] = None             # 拼音（帶調）
    py0: Optional[str] = None            # 拼音（去調，可索引）
    py2: Optional[str] = None            # 多音

    # 筆畫
    stroke: Optional[int] = None
    stroke_src: Optional[str] = None     # unihan / gene
    stroke_gene: Optional[int] = None    # character_gene 原值（與 Unihan 不同時保留）

    # 分類
    layer: Optional[str] = None          # 天-規律層 / 地-應用層 / 地-體用層
    cat: Optional[str] = None            # 分類路徑
    grid: Optional[str] = None           # 格位碼
    grid_name: Optional[str] = None      # 格位名

    # 義
    benyi: Optional[str] = None          # 本義（系統義：本義＋引申的加工體）
    benyi_sw: Optional[str] = None       # 本義（說文訓釋提煉）
    shuowen: Optional[str] = None        # 說文解字原文
    defn: Optional[str] = None           # 英文釋義（Unihan kDefinition）
    mod_def: Optional[list] = None       # 現代漢語釋義 [{pos,def,py,ex}]
    mod_def_src: Optional[str] = None    # moedict / moedict_s2t

    # 簡繁
    simp: Optional[str] = None
    trad: Optional[str] = None
    field_via: Optional[str] = None      # 簡繁繼承：分野從哪個字繼承來的

    # 字形
    cj: Optional[str] = None             # 倉頡碼
    cj_head: Optional[str] = None        # 倉頡首碼
    cj_class: Optional[str] = None       # 倉頡字形類
    fc: Optional[str] = None             # 四角號碼

    # 部首
    rad: Optional[str] = None            # 部首（串，合體字可能是「艸日」）
    rad_key: Optional[str] = None
    rad_shape: Optional[str] = None
    rad_src: Optional[str] = None        # gene / unihan / unihan_fix

    # 卦
    hex: Optional[str] = None
    hex_name: Optional[str] = None

    # 構形
    kind: Optional[str] = None           # duzi 獨體 / hezi 合體
    liushu: Optional[str] = None         # 六書
    stage: Optional[str] = None          # 字形階段
    parts: Optional[str] = None          # 部件拆分
    gloss: Optional[str] = None          # 構意說明

    # 多值結構
    rad_all: list = _field(default_factory=list)     # [str]
    field: list = _field(default_factory=list)       # [FieldTag]
    pos: list = _field(default_factory=list)         # [ConceptPos]
    axis: list = _field(default_factory=list)        # [AxisPos]

    @property
    def char(self):
        """兼容舊名"""
        return self.ch

    # ── 三層 ──
    def grid_pos(self):
        """格位層：問「這是什麼」→ (碼, 名)"""
        return (self.grid, self.grid_name) if self.grid else None

    def radical(self):
        """分野層：問「它屬於哪一類」→ [部首字]"""
        return self.rad_all or ([self.rad] if self.rad else None)

    def position(self, axis: Optional[str] = None):
        """座標層：問「它站在哪裡」"""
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

    def fields(self):
        """78 部語義分野 → [部字]"""
        return [f.char for f in self.field]

    def layers(self):
        """三層齊備情況"""
        return {
            "grid": self.grid is not None,
            "field": bool(self.field),
            "axis": bool(self.axis),
        }

    def __str__(self):
        bits = [self.ch]
        if self.py:
            bits.append(self.py)
        if self.stroke:
            bits.append(f"{self.stroke}畫")
        if self.rad:
            bits.append(f"部首 {self.rad}")
        if self.field:
            bits.append("分野 " + "/".join(self.fields()))
        if self.axis:
            bits.append("軸 " + "；".join(str(a) for a in self.axis))
        return " | ".join(bits)


class HanziMap:
    """字易三層地圖

    >>> m = HanziMap()
    >>> c = m.get("春")
    >>> c.stroke, c.rad, c.phase()
    (9, '艸日', '生')
    >>> m.radical("橡")
    ['木']
    """

    def __init__(self, data_dir: Optional[str] = None):
        self.data_dir = data_dir or _DEFAULT_DATA
        self._chars = {}
        self._bushou = []
        self._axis_flat = {}
        self.stats = {}
        self.backend = None
        self._load()

    # ── 載入 ──
    def _load(self):
        db = os.path.join(self.data_dir, "ziyi.db")
        if os.path.exists(db):
            self.backend = "sqlite"
            self._load_sqlite(db)
        else:
            self.backend = "jsonl"
            self._load_jsonl()

        for name in ("bushou", "axis", "stats"):
            fp = os.path.join(self.data_dir, f"{name}.json")
            if os.path.exists(fp):
                obj = json.load(open(fp, encoding="utf-8"))
                setattr(self, f"_{name}", obj)

    def _load_sqlite(self, db_path):
        con = sqlite3.connect(db_path)
        con.row_factory = sqlite3.Row

        # 四張關聯表先讀，按字歸檔
        rad_by = defaultdict(list)
        for r in con.execute("SELECT ch, rad FROM hanzi_radical ORDER BY ch, ord"):
            rad_by[r["ch"]].append(r["rad"])

        field_by = defaultdict(list)
        for r in con.execute("SELECT ch, field_ch, ord, is_head FROM hanzi_field ORDER BY ch, ord"):
            field_by[r["ch"]].append(FieldTag(char=r["field_ch"], pos=r["ord"],
                                              head=bool(r["is_head"])))

        pos_by = defaultdict(list)
        for r in con.execute("SELECT * FROM hanzi_pos ORDER BY ch"):
            pos_by[r["ch"]].append(ConceptPos(
                unit_id=r["unit_id"], group=r["grp"], hex=r["hex"], sub=r["sub"],
                weight=r["weight"], primary=bool(r["is_primary"]),
                basis=r["basis"], src=r["pos_src"]))

        axis_by = defaultdict(list)
        for r in con.execute("SELECT * FROM hanzi_axis ORDER BY ch, coord_num"):
            axis_by[r["ch"]].append(AxisPos(
                axis=r["axis"], branch=r["branch"], coord=r["coord"],
                coord_num=r["coord_num"], phase=r["phase"],
                basis=r["basis"], src=r["axis_src"]))

        for r in con.execute("SELECT * FROM hanzi"):
            ch = r["ch"]
            self._chars[ch] = Char(
                ch=ch, src=r["src"], py=r["py"], py0=r["py0"], py2=r["py2"],
                stroke=r["stroke"], stroke_src=r["stroke_src"], stroke_gene=r["stroke_gene"],
                layer=r["layer"], cat=r["cat"], grid=r["grid"], grid_name=r["grid_name"],
                benyi=r["benyi"], shuowen=r["shuowen"], defn=r["defn"],
                benyi_sw=r["benyi_sw"] if "benyi_sw" in r.keys() else None,
                mod_def=json.loads(r["mod_def"]) if ("mod_def" in r.keys() and r["mod_def"]) else None,
                mod_def_src=r["mod_def_src"] if "mod_def_src" in r.keys() else None,
                simp=r["simp"], trad=r["trad"], field_via=r["field_via"],
                cj=r["cj"], cj_head=r["cj_head"], cj_class=r["cj_class"], fc=r["fc"],
                rad=r["rad"], rad_key=r["rad_key"], rad_shape=r["rad_shape"],
                rad_src=r["rad_src"], hex=r["hex"], hex_name=r["hex_name"],
                kind=r["kind"], liushu=r["liushu"], stage=r["stage"],
                parts=r["parts"], gloss=r["gloss"],
                rad_all=rad_by.get(ch, []),
                field=field_by.get(ch, []),
                pos=pos_by.get(ch, []),
                axis=axis_by.get(ch, []),
            )
        con.close()

    def _load_jsonl(self):
        p = os.path.join(self.data_dir, "chars.jsonl")
        with open(p, encoding="utf-8") as f:
            for line in f:
                d = json.loads(line)
                self._chars[d["char"]] = Char(
                    ch=d["char"], src=d.get("src"), py=d.get("py"), py0=d.get("py0"),
                    py2=d.get("py2"), stroke=d.get("stroke"), stroke_src=d.get("stroke_src"),
                    stroke_gene=d.get("stroke_gene"), layer=d.get("layer"), cat=d.get("cat"),
                    grid=d.get("grid"), grid_name=d.get("grid_name"),
                    benyi=d.get("benyi"), shuowen=d.get("shuowen"), defn=d.get("defn"),
                    benyi_sw=d.get("benyi_sw"), mod_def=d.get("mod_def"),
                    mod_def_src=d.get("mod_def_src"),
                    simp=d.get("simp"), trad=d.get("trad"), field_via=d.get("field_via"),
                    cj=d.get("cj"), cj_head=d.get("cj_head"), cj_class=d.get("cj_class"),
                    fc=d.get("fc"), rad=d.get("rad"), rad_key=d.get("rad_key"),
                    rad_shape=d.get("rad_shape"), rad_src=d.get("rad_src"),
                    hex=d.get("hex"), hex_name=d.get("hex_name"),
                    kind=d.get("kind"), liushu=d.get("liushu"), stage=d.get("stage"),
                    parts=d.get("parts"), gloss=d.get("gloss"),
                    rad_all=d.get("rad_all") or [],
                    field=[FieldTag(**x) for x in (d.get("field") or [])],
                    pos=[ConceptPos(unit_id=x.get("unit_id"), group=x.get("group"),
                                    hex=x.get("hex"), sub=x.get("sub"), weight=x.get("weight"),
                                    primary=bool(x.get("primary")), basis=x.get("basis"),
                                    src=x.get("src")) for x in (d.get("pos") or [])],
                    axis=[AxisPos(axis=x["axis"], branch=x.get("branch"), coord=x["coord"],
                                  coord_num=x.get("num"), phase=x.get("phase"),
                                  basis=x.get("basis"), src=x.get("src"))
                          for x in (d.get("axis") or [])],
                )

    # ── 基本查詢 ──
    def __len__(self):
        return len(self._chars)

    def __contains__(self, ch):
        return ch in self._chars

    def __iter__(self):
        return iter(self._chars.values())

    def get(self, ch: str) -> Optional[Char]:
        return self._chars.get(ch)

    def grid(self, ch: str):
        c = self._chars.get(ch)
        return c.grid_pos() if c else None

    def radical(self, ch: str):
        c = self._chars.get(ch)
        return c.radical() if c else None

    def axis(self, ch: str, axis: Optional[str] = None):
        c = self._chars.get(ch)
        return c.position(axis) if c else None

    def phase(self, ch: str):
        c = self._chars.get(ch)
        return c.phase() if c else None

    def field(self, ch: str):
        """78 部語義分野"""
        c = self._chars.get(ch)
        return c.fields() if c else None

    # ── 反查 ──
    def by_phase(self, phase: str):
        """查某一相的所有軸字"""
        return [c.ch for c in self._chars.values()
                if any(a.phase == phase for a in c.axis)]

    def by_axis(self, axis: str):
        """查某條軸上的所有字，按座標排序"""
        hit = [(c, a) for c in self._chars.values()
               for a in c.axis if a.axis == axis]
        hit.sort(key=lambda x: (x[1].branch or "",
                                x[1].coord_num if x[1].coord_num is not None else 999))
        return hit

    def by_radical(self, rad: str):
        """查屬於某部首的所有字（按 rad_all 精確匹配）"""
        return [c.ch for c in self._chars.values() if rad in c.rad_all]

    def by_field(self, bu: str):
        """查屬於某個 78 部分野的所有字"""
        return [c.ch for c in self._chars.values()
                if any(f.char == bu for f in c.field)]

    def by_stroke(self, n: int, rad: Optional[str] = None):
        """按筆畫查，可選限定部首"""
        out = [c for c in self._chars.values() if c.stroke == n]
        if rad:
            out = [c for c in out if rad in c.rad_all]
        return sorted(c.ch for c in out)

    def by_layer(self, layer: str):
        """按層查：天-規律層 / 地-應用層 / 地-體用層"""
        return [c.ch for c in self._chars.values() if c.layer == layer]

    def by_src(self, src: str):
        """按來源查：gene / both / meta / gb"""
        return [c.ch for c in self._chars.values() if c.src == src]

    def search(self, kw: str, limit: int = 200):
        """在本義／說文／釋義／構意／現代義裡全文檢索（子串匹配）"""
        out = []
        for c in self._chars.values():
            texts = [c.benyi, c.benyi_sw, c.shuowen, c.defn, c.gloss]
            if c.mod_def:
                texts.extend(x.get("def", "") for x in c.mod_def)
            for t in texts:
                if t and kw in t:
                    out.append(c.ch)
                    break
            if len(out) >= limit:
                break
        return out

    # ── 字典與統計 ──
    def radicals(self):
        """78 部清單"""
        return self._bushou

    def axis_table(self):
        """四軸全表（按軸/分支分組）"""
        return self._axis_flat

    def coverage(self):
        """各字段覆蓋率"""
        n = len(self._chars)
        if not n:
            return {}
        cnt = defaultdict(int)
        for c in self._chars.values():
            for k in ("py", "stroke", "rad", "benyi", "benyi_sw", "shuowen", "defn",
                      "mod_def", "cj", "cj_class", "fc", "kind", "liushu", "stage",
                      "parts", "gloss", "layer", "cat", "grid", "hex"):
                if getattr(c, k):
                    cnt[k] += 1
            if c.rad_all:
                cnt["rad_all"] += 1
            if c.field:
                cnt["field"] += 1
            if c.pos:
                cnt["pos"] += 1
            if c.axis:
                cnt["axis"] += 1
            if c.simp or c.trad:
                cnt["simp_trad"] += 1
        return {k: (v, round(v / n * 100, 1)) for k, v in sorted(cnt.items())}
