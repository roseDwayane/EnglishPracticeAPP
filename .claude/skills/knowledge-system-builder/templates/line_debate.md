---
schema_version: "1.0"
id: D{NN}_{TopicShort}
type: line
name: "Debate: {A} vs {B}"
description: "{衝突的核心一句話}"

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
relation_type: debate
endpoints: []            # [P{NN}_{A}, P{NN}_{B}] 或 [F{NN}_{A}, F{NN}_{B}]
debate_status: open      # open | partial | converged

# === 跨層連結 ===
related_lines: []
related_planes: []
related_body: []
---

# Debate: {A} vs {B}

> **狀態**:open(未收斂)/ partial(部分收斂)/ converged(實質收斂)
> **衝突的維度**:{在哪個維度上競爭?規模?成本?準確度?可解釋性?}

---

## 雙方立場

### {A 立場}([[P{NN}_{A}]])
{核心主張、支持證據、典型 champion}

### {B 立場}([[P{NN}_{B}]])
{核心主張、支持證據、典型 champion}

## 衝突點具體展開

| 維度 | {A} | {B} | 證據 |
|---|---|---|---|
| ... | ... | ... | ... |

## 證據與論點

### 支持 {A}
- ...

### 支持 {B}
- ...

## 收斂跡象 / 未解之處
{業界目前傾向哪邊?或仍兩派並存?觀察期?}

## 對 Cary 的意義
{這個 debate 怎麼影響我的研究選擇 / 我該站哪邊 / 還是兩條路都跑?}

---

<!--
撰寫要點:
1. Debate 卡是「最有營養的關係卡」之一,值得獨立成卡
2. 雙方立場必須等比書寫,避免偏袒(即使有自己傾向也先把對方論點寫清)
3. status 用三檔:open / partial / converged
4. 詳見 _META.md §1.3 與 SKILL.md「對比關係(對立)— 最有營養的地方」
-->
