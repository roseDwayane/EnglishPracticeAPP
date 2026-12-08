---
schema_version: "1.0"
id: E{NN}_{Topic}_Lineage
type: line
name: "{Topic} Lineage"
description: "{譜系跨度與核心主軸}"

# === 三層 Tag ===
asjc: []
tags: []
domain: []
field: []

# === 生命週期 ===
status: draft
created: YYYY-MM-DD
updated: YYYY-MM-DD

# === Line 專屬 ===
relation_type: evolution
endpoints: []            # [P01, P02, P03, ...] 譜系經過的所有點

# === 跨層連結 ===
related_lines: []
related_planes: []
related_body: []
---

# Lineage: {Topic}

> **跨度**:{年份起} — {年份迄}
> **演化主軸**:{什麼壓力驅動了這條譜系?規模?問題暴露?資源?}

---

## 譜系時間線

| 年份 | 作品 / 作者 | 核心貢獻 | 前一代的限制 | 引用 |
|---|---|---|---|---|
| YYYY | {作品} | {貢獻} | {前一代為什麼不夠?} | [[P{NN}_{Name}]] |
| YYYY | ... | ... | ... | ... |

## 演化驅動力分析
{這條譜系為什麼會這樣演化?三類常見驅動:規模需求暴露舊方法極限、新硬體出現、新數學工具出現}

## 當前 SOTA / 終端
{目前最前沿的版本是什麼?[[P{NN}_{Latest}]]}

## 譜系內部的「不收斂」
{有沒有兩條同時並存的子譜系?如果有,它們的對立可獨立成 D 卡}

## 對 Cary 的意義
{我自己的工作落在這條譜系的哪一段?該複製哪幾代?該跳過哪幾代?}

---

<!--
撰寫要點:
1. Evolution 卡是「跨多代的時序敘事」,獨立成卡因為值得展開
2. 寫成時間線表格 + 演化驅動力分析 + 當前終端,比讀十篇個別論文有效
3. 每代都要有 wiki-link 到對應 Point 卡
4. 詳見 _META.md §1.3 與 SKILL.md「流程關係(演化)」
-->
