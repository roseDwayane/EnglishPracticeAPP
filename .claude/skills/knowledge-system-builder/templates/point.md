---
schema_version: "1.0"
id: P{NN}_{Name}
type: point
name: "{Full Name(領域公認名詞)}"
description: "{核心主張一句話 — 副標題}"

# === 三層 Tag(facet A/B/C) ===
asjc: []                 # Scopus ASJC 4-digit codes(見 reference/asjc_codes.md)
asjc_label: []
cpc: []                  # CPC patent codes(技術特徵明確時填)
cpc_label: []
tags: []                 # 自由 vocab,定期 consolidate

# === 領域 / 主題 ===
domain: []               # AI / Neuroscience / Math / ...
field: []                # 論文領域(NLP / CV / Speech / BCI ...)

# === 生命週期 ===
status: draft            # draft | wip | stable | deprecated
created: YYYY-MM-DD
updated: YYYY-MM-DD

# === 短句型關係(雙邊事實,Dataview 來源) ===
parent:                  # is-a 父類
parts: []                # part-of 子件
depends_on: []           # 學習/技術前置
caused_by: []            # 因果(被觸發)
causes: []               # 因果(觸發了)

# === 跨層連結 ===
related_lines: []
related_planes: []
related_body: []

# === Point 專屬 ===
source: ""               # citation key(如 SuEtAl2021)
year:                    # YYYY
claim_type: methodological  # theoretical | empirical | methodological | conceptual
---

# {Full Name(精確、領域公認的名詞)}

> **核心主張**:{一句論斷式描述。把它當副標題用——線/面/體不引用副標題,只引用標題,所以主張可隨理解修訂而不破壞引用網絡。}

## 來源
- 作者:
- 年份:
- 出處:
- citation key: ``
- 連結:

## 目的
{這個概念在試圖回答什麼問題。1-2 句。}

## 核心主張(展開)
{完整論述,扣住副標題,3-5 句。}

## 方法
{用什麼方式達成。技術 / 實驗 / 論證的關鍵。3-5 句。}

## 發現
{具體得到什麼結果。可包含關鍵數字、對照、效果。}

## 啟發
- **被啟發**:[[P{NN}_{Name}]] — {如何啟發}
- **啟發了**:[[P{NN}_{Name}]] — {如何被啟發}(隨時間補)

---

<!--
撰寫要點(寫完可刪除本段):
1. 標題 = 領域公認名詞(全稱+縮寫,如 "Rotary Position Embedding (RoPE)")
2. 副標題 = 一句論斷式主張(可隨理解修訂)
3. 6 欄位是底線,不是上限。寧可寫「不適用」也別省略
4. 每張點至少參與 1-2 條線(填 frontmatter 的 depends_on / caused_by 或 related_lines)
5. 對立線、類比線最有營養,新建點時主動想:這跟誰對立?跟誰類比?
6. 詳見 _META.md §1.2 與 SKILL.md「點:六欄位結構」
-->
