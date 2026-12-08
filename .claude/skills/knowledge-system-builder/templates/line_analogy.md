---
schema_version: "1.0"
id: A{NN}_{Source}_to_{Target}
type: line
name: "Analogy: {Source} → {Target}"
description: "{結構同構的核心一句話}"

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
relation_type: analogy
endpoints: []            # [P{NN}_{Source}, P{NN}_{Target}] 或 [F{NN}, F{NN}] 或 [B{NN}, B{NN}]

# === 跨層連結 ===
related_lines: []
related_planes: []
related_body: []
---

# Analogy: {Source} → {Target}

> **同構結構**:{一句話描述什麼是同構的關係(關係的關係,不是表面相似)}
> **跨域類型**:{單域內 / 跨子域 / 跨大域}

---

## Source 域:{Source 簡述}
{描述 source 的結構、I/O、運作機制}

## Target 域:{Target 簡述}
{描述 target 的結構、I/O、運作機制}

## 結構映射對照表

| Source 元素 | Target 元素 | 映射理由 |
|---|---|---|
| {元素 A} | {元素 A'} | {為什麼這兩個對應?} |
| {元素 B} | {元素 B'} | ... |

## 哪些細節同構,哪些不同構?

### 同構部分(可移植)
- {結構 1}
- ...

### 不同構部分(陷阱)
- {差異 1}:Source 假設 X 成立,Target 中 X 不成立 → 直接照搬會錯
- ...

## 這個類比能幫我做什麼?

1. **直接借用**:{哪些方法可以從 Source 域搬到 Target 域}
2. **間接啟發**:{哪些設計問題可以用 Source 的思路重新組織}
3. **預測**:{Source 域的下一步演化會怎麼影響 Target?}

---

<!--
撰寫要點:
1. Analogy 是「結構同構」(Gentner Structure-Mapping):映射的是「關係的關係」,不是表面相似
2. 跨域 Analogy 是 Munger latticework 的具體呈現,值得獨立成卡
3. 「哪些不同構」比「哪些同構」更值得寫——讀者一年後重看,陷阱比啟發更需要提醒
4. 詳見 _META.md §1.3 與 SKILL.md「類比關係(跨域同構)— 最被低估的金礦」
-->
