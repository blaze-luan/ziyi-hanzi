# 數據字典

## chars.jsonl

4,456 行，每行一個漢字的完整三層信息（UTF-8，每行一個 JSON 物件）。

### 字段

| 字段 | 類型 | 說明 |
|---|---|---|
| `char` | string | 漢字本字 |
| `in_meta` | bool | 是否在字易主表（4,419 字）中。`false` 表示由軸表／部屬表補入 |
| `unit_id` | string\|null | 單元 ID，如 `ziyi_春` |
| `kind` | string\|null | `duzi`（獨體）／`compose`（組合） |
| `liushu` | string\|null | 六書，如「會意，形聲」 |
| `stage` | string\|null | 字體階段，如「甲骨文」 |
| `benyi` | string\|null | 本義 |
| `grid_hex` | string\|null | 256 碼格位（十六進位，如 `0B`） |
| `grid_name` | string\|null | 格位名，如「副詞」 |
| `parts` | string\|null | 部件拆解 |
| `compose_gloss` | string\|null | 組合字釋義 |
| `radicals` | string[] | 所屬部首，如 `["日"]` |
| `concept_pos` | object[] | 概念格位明細（一字可多格） |
| `axis` | object[] | 軸座標（一字可多軸） |

### concept_pos 子結構

| 字段 | 類型 | 說明 |
|---|---|---|
| `group_hex` | string | 上卦，16 大類 |
| `hex` | string\|null | 完整 256 碼；null 表示只到大類 |
| `sub` | string\|null | 細分碼，如 `A0-1` |
| `weight` | float | 權重 0–1 |
| `primary` | bool | 是否主格位 |
| `basis` | string\|null | 判定依據 |
| `src` | string\|null | 來源 |

### axis 子結構

| 字段 | 類型 | 說明 |
|---|---|---|
| `axis` | string | 軸：`時`／`空`／`序`／`量`／`極` |
| `branch` | string | 分支：天干／地支／季節／時段／方位／次第／數／度量／極性 |
| `coord` | string | 座標值，如「春」 |
| `coord_num` | int\|null | 數值化座標，便於排序 |
| `phase` | string\|null | 相：`生`／`住`／`異`／`滅`／`中` |
| `basis` | string\|null | 依據 |
| `src` | string\|null | 來源 |

### 範例

```json
{
  "char": "春",
  "in_meta": true,
  "kind": "duzi",
  "liushu": "會意，形聲",
  "stage": "甲骨文",
  "benyi": "陽光至，草木欣欣向榮，每年第一季也。",
  "grid_hex": null,
  "grid_name": null,
  "radicals": ["日"],
  "concept_pos": [],
  "axis": [{
    "axis": "時", "branch": "季節", "coord": "春",
    "coord_num": 1, "phase": "生", "basis": "萬物始生", "src": "四時"
  }]
}
```

---

## bushou.json

78 個部首，按四大類分組。

| 字段 | 類型 | 說明 |
|---|---|---|
| `radical` | string | 部首字 |
| `group` | string | 四大類：哲理類／筆劃類／人體類／字形類／擴展類 |
| `motto` | string\|null | 類口訣 |
| `gloss` | string | 分類涵意 |
| `page` | int\|null | 書頁 |
| `alias` | string\|null | 異體歸併字 |
| `verified` | bool | 是否正文驗證 |
| `note` | string\|null | 備註 |

---

## axis.json

96 個軸字，按「軸 → 分支 → 座標」三層嵌套，便於人讀。

```json
{
  "時": {
    "季節": [
      {"coord": "春", "num": 1, "phase": "生", "char": "春", "basis": "萬物始生"}
    ]
  }
}
```

完整軸表：

```
時·天干 10   甲(生) 乙(生) 丙(住) 丁(住) 戊(中) 己(中) 庚(異) 辛(異) 壬(滅) 癸(滅)
時·地支 12   寅卯辰(生) 巳午未(住) 申酉戌(異) 亥子丑(滅)
時·季節  4   春(生) 夏(住) 秋(異) 冬(滅)
時·時段  4   朝(生) 晝(住) 夕(異) 夜(滅)
空·方位 32   中(樞) 東南西北(四正) 旁側傍邊畔隅陬陲(側) 際涯表裏頂底端末垠(界)
序·次第 11   始初首孟伯(生) 仲(住) 叔(異) 季終尾番(滅)
序·世代  1   世
量·數   13   一二三(生) 四五六(住) 七八九(異) 十(滅) 百千萬
量·度量  7   毫釐分寸尺丈引
極·極性  2   正(+1) 反(-1)
```

**相分佈**：生 16｜住 12｜異 16｜滅 17｜中 4｜無 31

---

## stats.json

全局統計。

```json
{
  "total_chars": 4456,
  "in_meta": 4419,
  "orphan_filled": 37,
  "duzi": 546,
  "compose": 3873,
  "with_grid": 526,
  "with_radical": 3637,
  "with_axis": 96,
  "radicals": 78,
  "axis_entries": 96,
  "concept_pos_entries": 533,
  "char_bushou_entries": 3637,
  "phase_dist": {"none": 31, "生": 16, "住": 12, "異": 16, "滅": 17, "中": 4}
}
```

---

## 已知限制

1. **主表不含全部常用字。** 字易主表 4,419 字以「需要講解結構」的字為主，GB2312 一級常用字只覆蓋 37.6%（缺「一」「人」「日」「上」「下」「天」等）。軸表／部屬表有的字已補入並標 `in_meta: false`，共 37 字。

2. **格位只覆蓋 526 字。** 其餘 3,930 字無 256 碼格位。

3. **軸只覆蓋 96 字。** 且一字多軸時，軌跡取首軸。

4. **消歧只做了爻辭一種規則。** 同字多義的其他情形（如「子」既是兒子又是子時）需靠格位層判斷。

5. **部分部件拆解有誤。** 已知「青」被誤切為「网」等 17 字，已用覆蓋表繞過，原始 `parts` 未改。
