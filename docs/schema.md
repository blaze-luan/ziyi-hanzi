# 數據模式（Schema）

> 15,039 字 / 78 部 / 96 軸字 / 526 格位
> 版本 v0.3.0（2026-11-28）

---

## 一、文件清單

```
data/chars.jsonl    15,039 行，每行一個字的完整記錄（39 字段）
data/ziyi.db        SQLite 關係庫，8 張表，10.1 MB
data/bushou.json    78 部字典
data/axis.json      96 軸字，按軸／分支分組（嵌套，便於人讀）
data/stats.json     全局統計
```

**兩種後端，語義完全一致。** `HanziMap` 優先讀 `ziyi.db`（一次全讀進內存，之後查詢零 IO）；沒有 db 時自動回落讀 `chars.jsonl`。`m.backend` 告訴你當前用的是哪個。

---

## 二、chars.jsonl 的 39 個字段

JSONL 每行一個 JSON 對象。**無值的字段直接不出現**（不是寫 `null`）。

### 身份與讀音

| 字段 | 類型 | 說明 |
|---|---|---|
| `char` | str | 漢字本體，主鍵 |
| `src` | str | 來源：`gene` 基因庫 / `both` 兩源都有 / `gb` GB2312 補 / `meta` 元字 |
| `py` | str | 拼音，帶聲調（`chūn`） |
| `py0` | str | 拼音去聲調，可索引（`chun`） |
| `py2` | str | 多音字全表（`21496.100:chūn,chǔn`，前段是 Unihan kIRG 碼位） |

### 筆畫

| 字段 | 類型 | 說明 |
|---|---|---|
| `stroke` | int | 筆畫數，**以 Unihan 為準** |
| `stroke_src` | str | `unihan` / `gene`，這個值從哪來 |
| `stroke_gene` | int | `character_gene` 原值，僅在與 Unihan 不一致時保留，供溯源 |

### 分類

| 字段 | 類型 | 說明 |
|---|---|---|
| `layer` | str | 所屬層，5 個取值（見 §六·3） |
| `cat` | str | 分類路徑（`天-法-基本`） |
| `grid` | str | 格位碼，2 位（`00`） |
| `grid_name` | str | 格位名，**只有 526 字有**（見 §六·1） |

### 義

| 字段 | 類型 | 說明 |
|---|---|---|
| `benyi` | str | **系統義**：本義＋引申的加工體，帶本體系語彙（`元始，數目之基本；最全的系統…`） |
| `benyi_sw` | str | **造字本義**：從說文訓釋提煉（`玉之美者`、`齧人飛蟲`），11,652 條 |
| `shuowen` | str | 說文解字原文，11,666 條 |
| `defn` | str | 英文釋義（Unihan `kDefinition`），12,914 條 |
| `mod_def` | list | **現代漢語釋義**，`[{pos, def, py?, ex?}]`，10,935 條 |
| `mod_def_src` | str | `moedict`（直接命中）/ `moedict_s2t`（簡體借繁體訓釋） |

**義分四層，不可互相替代：**

```
benyi_sw  為什麼這麼寫   ← 說文訓釋
mod_def   現在怎麼用     ← 教育部《重編國語辭典修訂本》（萌典鏡像，CC BY 4.0）
benyi     本體系裡是什麼 ← 本專案加工
defn      英文怎麼說     ← Unihan
```

`mod_def` 結構：

```json
[{"pos": "動", "def": "敲擊、捶擊、毆打", "py": "dǎ", "ex": "「打棒球」、「打鐵趁熱」。"},
 {"pos": "動", "def": "攻擊、戰鬥", "py": "dǎ"},
 {"pos": "動", "def": "消除、除去", "py": "dǎ"}]
```

規則：多音字取義項最多的主讀音；義項保持辭典原文順序（原文按常用度排）；每字最多 8 義、單義 ≤80 字、總量 ≤900 字節；引文與例句剝離到 `ex` 或不收。

覆蓋：15,039 字中 10,935（72.7%）；GB2312 6,763 字中 6,485（95.9%）。缺的 4,104 字集中於擴展 A/B 區生僻字，無可靠中文源，不強補。

### 簡繁

| 字段 | 類型 | 說明 |
|---|---|---|
| `simp` | str | 簡體形 |
| `trad` | str | 繁體形 |
| `field_via` | str | 簡繁繼承：分野是從哪個字繼承來的 |

### 字形

| 字段 | 類型 | 說明 |
|---|---|---|
| `cj` | str | 倉頡碼（`QKA`） |
| `cj_head` | str | 倉頡首碼（`Q`） |
| `cj_class` | str | 倉頡字形類（`手`） |
| `fc` | str | 四角號碼（`5060.3`） |

### 部首

| 字段 | 類型 | 說明 |
|---|---|---|
| `rad` | str | 主部首。**合體字可能是串**（`艸日`） |
| `rad_all` | [str] | 部首列表，**這才是可信的**（`["艸","日"]`） |
| `rad_key` | str | 部首鍵（`q1`） |
| `rad_shape` | str | 部首對應的字形類（`手`） |
| `rad_src` | str | `gene` / `unihan` / `unihan_fix`，這個部首從哪來 |

### 卦

| 字段 | 類型 | 說明 |
|---|---|---|
| `hex` | str | 卦碼 |
| `hex_name` | str | 卦名 |

### 構形

| 字段 | 類型 | 說明 |
|---|---|---|
| `kind` | str | `duzi` 獨體 / `compose` 合體（見 §六·2） |
| `liushu` | str | 六書（`會意，形聲`） |
| `stage` | str | 字形階段（`甲骨文`） |
| `parts` | str | 部件拆分 |
| `gloss` | str | 構意說明 |

### 四個多值結構

| 字段 | 類型 | 說明 |
|---|---|---|
| `rad_all` | [str] | 部首列表 |
| `field` | [obj] | 78 部語義分野，見下 |
| `pos` | [obj] | 精確格位，見下 |
| `axis` | [obj] | 四軸坐標，見下 |

---

## 三、`field` —— 78 部語義分野

**分野與部首不是一回事。** 部首是字形歸類（按筆形），分野是語義歸類（按義類）。一個字可屬多個分野，一個分野可跨多個部首。

```json
"field": [
  {"char": "水", "pos": 0, "head": false}
]
```

| 鍵 | 說明 |
|---|---|
| `char` | 部字 |
| `pos` | 在該部內的序位 |
| `head` | 是否為該部的部首字 |

共 4,218 條，覆蓋 28.0% 的字。

---

## 四、`pos` —— 精確格位

`grid` 是 2 位粗碼（164 個格位名），`pos` 是精確到單元的位置。只有 526 字有。

```json
"pos": [
  {"unit_id": "...", "group": "...", "hex": "...", "sub": "...",
   "weight": 1.0, "primary": true, "basis": "...", "src": "..."}
]
```

| 鍵 | 說明 |
|---|---|
| `unit_id` | 格位單元 ID |
| `group` | 所屬組 |
| `hex` | 卦碼 |
| `sub` | 子位 |
| `weight` | 權重 |
| `primary` | 是否主位 |
| `basis` | 依據 |
| `src` | 來源 |

共 526 條。

---

## 五、`axis` —— 四軸坐標

96 個軸字，一字可站多軸。**四軸不是四個坐標系，是同一條脈搏的四個探頭。**

```json
"axis": [
  {"axis": "時", "branch": "季節", "coord": "春", "num": 1,
   "phase": "生", "basis": "萬物始生", "src": "四時"}
]
```

| 鍵 | 說明 |
|---|---|
| `axis` | 軸：`時` / `空` / `序` / `量` / `極` |
| `branch` | 分支：天干 / 地支 / 季節 / 時段 / 方位 / 次第 / 數 / 度量 / 極性 |
| `coord` | 座標值（`春`） |
| `num` | 座標序數（`1`） |
| `phase` | 相：`生` / `住` / `異` / `滅` / `中` |
| `basis` | 依據 |
| `src` | 來源 |

共 96 條。相的分佈：

```
生 16    住 12    異 16    滅 17    中 4    無相 31
```

---

## 六、五個必須知道的口徑

### 1. `grid` 與 `grid_name` 是兩個概念

```
grid        12,914 字有值    2 位粗碼（'00'、'21'）
grid_name      526 字有值    精確格位名
```

有 `grid` 不等於有 `grid_name`。不要混。

### 2. `kind` 只有 `duzi` 和 `compose`

```
duzi      546    獨體
compose  3,873   合體
未標    10,620
```

**沒有 `hezi`。** 早期文檔寫 `hezi` 是錯的。

### 3. `layer` 有 5 個取值

```
地-体用层  6,523
地-应用层  3,102
天-规律层  1,327
天-认知层  1,468
未標       2,619
```

注意數據裡是**簡體**（`体用`、`规律`），不是繁體。查詢時要用數據原值。

### 4. 筆畫以 Unihan 為準

「之」4 畫、「及」3 畫，都是康熙口徑。與現代常用筆順不同，這是刻意的：本庫的分類體系建立在傳統字書上，筆畫必須跟字書一致。

`stroke_gene` 保留原基因庫的值，只在兩者不一致時出現，供溯源比對。

### 5. 部首以 `rad_all` 為準，不以 `rad` 為準

`rad` 對合體字可能是串（`艸日`），`rad_all` 是拆開的列表。

15,039 字的 `rad_all` **100% 有值**。其中 607 個字的部首是後期用 Unihan `kRSUnicode` 反推修正的（`rad_src = unihan_fix`）——這批原本的 `rad` 是倉頡首碼反推出的聲旁／形旁部件（如「光」→`ㄦ`、「先」→`之`、「劣」→`少`），不是部首。

---

## 七、SQLite 8 張表

```sql
hanzi            15,039   主表，36 字段中的 32 個（4 個多值結構拆表）
hanzi_radical    15,097   部首多值（ch, rad, ord）
hanzi_field       4,218   78 部分野（ch, field_ch, ord, is_head）
hanzi_pos           526   精確格位（ch, unit_id, grp, hex, sub, weight, is_primary, basis, pos_src）
hanzi_axis           96   四軸坐標（ch, axis, branch, coord, coord_num, phase, basis, axis_src）
bushou               78   78 部字典（id, ch, grp, motto, gloss, alias, note, verified, n_chars）
grid_code           164   格位碼字典（code, name）
meta                  —   元信息（k, v）
```

索引：`stroke` / `rad` / `cj_class` / `src` / `layer` / `cat` / `kind` / `grid` / `py0`，另加 `hanzi_radical(rad)` / `hanzi_field(field_ch)` / `hanzi_pos(hex)` / `hanzi_axis(axis, coord)` / `hanzi_axis(phase)`。

**沒有建 FTS。** 15,039 行規模下 `LIKE '%字%'` 已是毫秒級（實測 2.6 ms）。遷到 MySQL 可加 `FULLTEXT(benyi, shuowen)`，PostgreSQL 可加 `pg_trgm`。

### 常用查詢

```sql
-- 木部 15 畫的字
SELECT h.ch FROM hanzi h
  JOIN hanzi_radical r ON r.ch = h.ch
 WHERE r.rad = '木' AND h.stroke = 15;

-- 「生」相的所有軸字
SELECT ch, axis, coord FROM hanzi_axis WHERE phase = '生' ORDER BY axis, coord_num;

-- 某部首下按筆畫排序
SELECT h.ch, h.stroke FROM hanzi h
  JOIN hanzi_radical r ON r.ch = h.ch
 WHERE r.rad = '水' ORDER BY h.stroke, h.ch;

-- 本義含水或火
SELECT ch, benyi FROM hanzi WHERE benyi LIKE '%水%' OR benyi LIKE '%火%';

-- 各層字數
SELECT COALESCE(layer,'未標'), COUNT(*) FROM hanzi GROUP BY layer ORDER BY 2 DESC;
```

---

## 八、字段覆蓋率

```
py          15,039  100.0%      rad_all     15,039  100.0%
stroke      15,039  100.0%      cat         12,914   85.9%
defn        12,914   85.9%      grid        12,914   85.9%
shuowen     11,666   77.6%      cj          11,570   76.9%
cj_class    11,570   76.9%      fc           9,568   63.6%
benyi        5,738   38.2%      field        4,218   28.0%
gloss        3,986   26.5%      axis            96    0.6%
pos            526    3.5%
```

完整數字見 `data/stats.json`，或跑 `ziyi cov`。

---

## 九、版本與來源

```
Unihan         Unicode 18.0.0（2026-07-31）
               kRSUnicode 在 Unihan_IRGSources.txt（不在 RadicalStrokeCounts）
倉頡           character_gene
說文           說文解字注
筆畫           Unihan kTotalStrokes
```

數據是累積的，不是一次成型。每次修一批髒值都在 `rad_src` / `stroke_src` / `field_via` 留痕，可追溯。

授權：CC BY-NC-SA 4.0
