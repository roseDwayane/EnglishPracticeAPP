---
schema_version: "1.0"
id: L{NN}_{ChainTopic}
type: line
name: "Causal Chain: {ChainTopic}"
description: "{因果鏈描述一句話}"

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
relation_type: causal
endpoints: []            # 完整鏈經過的所有 Point

# === 跨層連結 ===
related_lines: []
related_planes: []
related_body: []
---

# Causal Chain: {ChainTopic}

> ⚠️ **何時獨立成卡**:因果關係的**個別實例**通常記在 Point 的 frontmatter(`caused_by` / `causes`)。**只有當因果是多步敘事**(A → B → C → D 且每步需要說明)才升格獨立卡。

---

## 完整鏈條

```
{A} ──→ {B} ──→ {C} ──→ {D}
```

或更具體:
- 起點:[[P{NN}_{A}]]
- 中繼 1:[[P{NN}_{B}]]
- 中繼 2:[[P{NN}_{C}]]
- 終點:[[P{NN}_{D}]]

## 每一步的機制

### {A} → {B}
**為什麼 A 會導致 B?** {機制說明}
**證據**:{支持這條因果的論文或數據}

### {B} → {C}
**為什麼 B 會導致 C?**
**證據**:

### {C} → {D}
**為什麼 C 會導致 D?**
**證據**:

## 反例與例外

{在什麼情況下這條鏈會斷?}
- 反例 1:在 {條件} 下,A 反而不會導致 B,因為 {機制中斷理由}
- ...

## 這條鏈如果繼續延伸會到哪?

{基於目前趨勢,D 之後會發生什麼?推測 {E} 並標 confidence}

## 對 Cary 的意義
{我自己的研究如果處於這條鏈的某段,該如何利用?}

---

<!--
撰寫要點:
1. 升格獨立卡的門檻高:必須是「多步」+「每步需要解釋」
2. 簡單的單跳因果(A → B,一句話講完)記在 Point frontmatter 即可
3. 詳見 _META.md §1.3 與 SKILL.md「因果關係」
-->
