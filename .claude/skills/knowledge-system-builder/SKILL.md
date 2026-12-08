---
name: knowledge-system-builder
description: Build, restructure, or deepen mastery of a domain using the 點線面體 (Points / Lines / Planes / Body) knowledge system framework. Points are atomic knowledge units with 6 traceable fields (source, purpose, claim, method, findings, lineage). Lines are 6 relationship types (causal, evolutionary, hierarchical, contrastive, dependency, analogical). Planes are 2D theoretical modules defined by 5 diagnostic questions. The body is a 3D operational system defined by 7 questions covering modules, dependencies, I/O, feedback loops, and real-problem applications. Use this skill whenever the user wants to systematically master a field, restructure existing notes or research summaries into a knowledge system, extract structured concept notes, identify relationships, or model a field as a working system. Triggers include "建構知識系統", "整理領域知識", "點線面體", "Zettelkasten", "permanent notes", "MOC", "掌握一個領域", "build a knowledge system". Also trigger proactively when the user uploads substantial study notes and asks to organize them.
---

# 點線面體:知識系統建構框架

這套方法論把一個領域的知識拆成四個層次,從原子化的概念一路組織到可運作的系統。它的目的不是「整理筆記」,而是讓使用者能**真正掌握領域、把領域當成可操作的機器、用整個系統解決真實問題**。

## 整合說明(v1.1 — 加入統一知識系統)

> 本 Skill 已整合進 Cary 的個人統一知識系統,設計憲法見 [`20_Knowledge/_META.md`](../../../20_Knowledge/_META.md)。
> **真相來源**:Schema、Tag 系統、命名規範等具體定義皆以 `_META.md` 為準;本 Skill 文件聚焦於「**怎麼用**」(教學)。
> **工具鏈藍圖**:見 [`20_Knowledge/BLUEPRINT.md`](../../../20_Knowledge/BLUEPRINT.md)。
> **變更歷史**:見 [`20_Knowledge/CHANGELOG.md`](../../../20_Knowledge/CHANGELOG.md)。

### v1.1 新增重點(對應 _META.md)

1. **Frontmatter Canonical Schema**(`_META.md §2.1`):每張卡都有 `schema_version: "1.0"`、三層 Tag(asjc / cpc / tags)、短句型關係欄位(parent / parts / depends_on / caused_by / causes)、跨層連結欄位(related_lines / related_planes / related_body)。
2. **三層 Tag 系統**(`_META.md §3`):
   - **Facet A — ASJC**(學術分類,外部標準,永不修改)— 見 `reference/asjc_codes.md`
   - **Facet B — CPC**(專利分類,外部標準,永不修改)— 見 `reference/cpc_common.md`
   - **Facet C — tags**(個人 vocab,定期 consolidate)
3. **關係 6 種的形式經濟**(`_META.md §1.3`):
   - 對立 / 演化 / 類比 → 預設獨立卡(D / E / A)
   - 因果 / 層級 / 依賴 → 預設 frontmatter 欄位
   - 升格規則:**形式跟著論證深度走,不跟關係類型走**(任何 ≥3 段論證的關係實例都該獨立成卡)
   - 詳細判定流程見 `reference/relation_decision_tree.md`
4. **Body 兩種角色**(`_META.md §1.5`):
   - `B01-B0n`:**descriptive**(客觀重建某領域的標準系統)
   - `B9x`(B91-B99):**prescriptive**(主觀的個人研究計畫 / roadmap)
5. **三種使用模式**(`_META.md §6`):
   - 閱讀模式(Reader)— 撈相關卡 + 拓樸排序生成 ad-hoc MOC
   - 靈感模式(Ideator)— 把粗糙靈感擴展成 KB-supported draft
   - 輸出模式(Writer)— 從 KB 派生論文 / 計畫 / 專利 / 書 / 演講

### 三種使用模式提問範本

#### 閱讀模式 prompt 範本
```
我想搞懂 {topic}。請從知識系統撈出所有相關 Points、判斷它們的 depends_on 關係,
給我一條最短學習路徑(拓樸排序),包含必要前置 + 旁路補充(對立 / 演化 / 類比卡)。
產出存到 20_Knowledge/_MOC/_adhoc/<timestamp>_{topic}.md。
```

#### 靈感模式 prompt 範本
```
我有個粗糙靈感:{idea}。請:
1. 找出這個靈感最可能對應到哪個 Plane 的 Q5(常見錯誤)或 Body 的 Q3/Q6 缺口
2. 從 KB 撈支持的 Points + Lines + 對立的 Debates + 類比啟發
3. 生成結構化論證骨架,標出每段引用的卡片
4. 產出存到 50_Output/Drafts/<timestamp>_{idea}.md
```

#### 輸出模式 prompt 範本
```
產出一份 {paper | proposal | patent | book | talk}:主題 = {topic},受眾 = {audience}。
從 KB 派生時:
- 論文 → 拉一個 Plane 的 Q4 vs Q5 張力 + 引用相關 Points
- 計畫 → 拉一個 Body 的回饋循環 + Q3 前置/後置 + Q7 真實問題
- 專利 → 找 (Plane × Body) 交叉 embodiment + 撈相關 CPC 找 prior art
- 書 → 串多個 Planes,加敘事
- 演講 → 從 Body 抽 3 個關鍵 Plane,加類比卡
產出存到 50_Output/<type>/。
```

### 升格規則速查(對應 `_META.md §9.5` _LAB → _META 畢業流程)

| 改動 | 儀式 | 對應位置 |
|---|---|---|
| 想到新欄位 / 新模板 | 先寫 `_LAB.md` 待孵化段 | `20_Knowledge/_LAB.md §1` |
| 冷卻 ≥2 週仍有效 | 走 §9.3 紀律階梯 | `_META.md §9.3` |
| 重構 schema | bump `schema_version` + 寫 migration | `.claude/migrations/` |

### 本 Skill 的內部資源

| 路徑 | 內容 |
|---|---|
| **`reference/design_constitution.md`** | **設計憲法**(四層架構正式定義、Frontmatter schema、tag 系統、生命週期、三種使用模式、§9 演化策略)— 真相來源,先讀這份 |
| **`reference/tooling_blueprint.md`** | **工具鏈施工藍圖**(Skill/Hook/MCP/Subagent/Migration 五元件 + M0–M6 里程碑) |
| `reference/asjc_codes.md` | 領域常用 ASJC 4-digit 代碼 |
| `reference/cpc_common.md` | AI/ML/EEG 常用 CPC 代碼 |
| `reference/relation_decision_tree.md` | 6 種關係判定 + 升格決策 |
| `templates/point.md` 等 10 份 | 卡片骨架(對齊 v1.0 schema) |
| `examples/example_point.md` | P03_RoPE(改寫對齊新 schema) |
| `examples/example_plane.md` | F01_Architecture |
| `examples/example_body.md` | B01_LLM_Training_System |

> `design_constitution.md` 與 `tooling_blueprint.md` 源自 **LargeEEGModel_UnifiedArch (LEM)** 衛星專案的實戰沉澱,於 2026-05-18 promote 進核心 skill。LEM 端保留 stub 指回此處。所有方法論細節(原本散在 `_META.md §x` / `BLUEPRINT.md §x` 的引用)現在都在 `reference/design_constitution.md` / `reference/tooling_blueprint.md` 內可找到。

---

## 核心方法論

四個層次,從原子到系統,從理論到實踐,從靜態到動態:

### 點(Points)— 基本知識元件

從來源(論文、書籍、文章)裡拆出獨立的知識單位。每個點包含 **6 個欄位**:

1. **來源**:作者、年份、出處、連結
2. **目的**:這個概念在試圖回答什麼問題
3. **核心主張**:一句話論斷(這個點當下的核心觀點)
4. **方法**:用什麼方式達成
5. **發現**:具體得到什麼結果
6. **啟發**:被誰啟發、又啟發了誰

**標題與副標題的分工(關鍵設計)**:
- **標題 = 精確、領域公認的名詞**(例如 `Mixture-of-Experts`、`Grouped-Query Attention`、`Chinchilla Scaling Law`)
- **副標題 = 該概念的核心主張**(一句論斷式描述)

這樣設計是為了讓**線、面、體能精準引用點而不顯冗長**。名詞是穩定的識別符——它在使用者一年後重看仍是同一個東西;主張是當下的理解,可能隨深入而修訂。把兩者分離,系統就不會因為主張更新而連鎖崩壞。**6 個欄位是「點」之所以可信、可追溯、可被網絡引用的基礎**。

### 線(Lines)— 六種關係

點之間的關係,定義領域的邏輯。**六種類型**:

1. **因果關係**:A 導致 B
2. **流程關係(演化)**:A → A' → A''(時序遞進)
3. **層級關係**:A 是 B 的子類 / A 是 B 的組成部分
4. **對比關係(對立)**:A 與 B 競爭、互斥、是不同陣營
5. **依賴關係**:A 需要 B 才能成立
6. **類比關係**:A 與 B 結構同構(常跨領域)

**線比點更有價值**——一張沒有外連的點是失敗的點。每張點都應該至少參與 1–2 條線。

### 面(Planes)— 2D 學術理論模組

把相關的點與線組織成自成一體的「理論模組」。每個面用 **5 個診斷問題**定義:

1. 這個模組**解決什麼問題**?
2. 它包含哪些**核心概念**?
3. 這些概念之間有什麼**關係**?
4. 這個模組有哪些**常用方法**?
5. 這個模組的**常見錯誤**是什麼?

面是「2D」的:平的、靜態的、停留在抽象理論層次。掌握一個面 = 能完整解釋某個理論模組。

### 體(Body)— 3D 現實系統

把所有面組合成能運作的整體系統,用來解決真實問題。用 **7 個診斷問題**定義:

1. 這個領域的**核心目標**是什麼?
2. 它由哪些**主要模組(面)**組成?
3. 哪些模組是**前置**,哪些是**後置**?
4. 每個模組的**輸入和輸出**是什麼?
5. 模組之間如何**互相影響**?
6. 這個系統有哪些**回饋循環**?
7. 如何用整個系統**解決真實問題**?

體是「3D」的,因為包含了:**深度**(模組內部)、**依賴**(模組間順序)、**動態**(回饋循環)、**應用**(真實問題)。

**關鍵差異:面是「知道什麼」,體是「能做什麼」**。一個到面的人能解釋理論;一個到體的人能把領域當成機器來操作。

**體的最強應用 = 跨領域整合**。當你能把一個領域的「體」當工具,去解決原本不屬於這個領域的問題時(例如把 LLM 訓練系統套到 EEG 領域),你就在做 Munger latticework 式的跨域整合。這不是體的全部,是體最有威力的形態。

## 三種使用情境與工作流程

辨識使用者處於哪種情境,流程不同。

### 情境 A:從零建構新領域

使用者剛開始接觸一個領域,想系統性掌握。

1. **領域掃描**:讀 2–3 本入門書目錄、1 篇 review paper、頂尖大學 syllabus。找高頻概念。
2. **點的清單**:列出 50–80 個核心知識單元。先廣後深。對主要的點先填 6 欄位。
3. **草擬體 v0.1**:粗糙的系統地圖——核心目標是什麼、有哪幾個主要模組、大致的依賴順序。**先有粗糙的體,點和面才有地方掛**。
4. **建立樞紐面**:挑 2–3 個最核心的面(模組),用 5 個問題完整填寫。
5. **線的網絡**:在點之間刻意建立 6 種線。對立線、類比線優先。
6. **迭代**:每讀新材料就更新點線面體,大約每 15–25 篇材料重寫一次體 MOC。

### 情境 B:重構現有材料(最常見)

使用者已經有大量整理(論文摘要、學習筆記、技術文件、整合報告),想轉成知識系統。

1. **診斷**:先掃讀全文,然後用一段話告訴使用者「這份材料現在的形態是什麼」。常見診斷:
   - 「這是教科書式整合,完整但線性,缺乏溯源結構」
   - 「概念都嵌在章節裡,無法被獨立引用」
   - 「線是隱性的,讀完就消失」
   - 「停留在面的層次,沒有體——讀者能解釋但不會操作」
   - 「缺乏對使用者獨特角度的明確化」
   
   **診斷比方案重要**。沒有診斷,使用者不知道為什麼要重構。

2. **點:用 6 欄位重新整理 30–80 個關鍵點**。從章節嵌入式變獨立論斷式,並補齊 6 欄位(尤其是「啟發」這欄,把點之間的源流關係挖出來)。

3. **線:用 6 種類型遍歷**。明確點名材料中隱性的因果、演化、層級、對立、依賴、類比關係。對立線、類比線是最有營養的,要刻意找。

4. **面:設計 4–7 個 2D 模組**。每個面用 5 個問題填完整。

5. **體:用 7 個問題建構 3D 系統**。**這是最容易被忽略也最有價值的一步**。問:這個領域的核心目標是什麼?模組順序為何?有什麼回饋循環?能解決什麼真實問題?如果使用者有跨領域應用,把它寫成體的最強形態。

6. **執行建議**:給三波執行計畫(體骨架 → 點與面 → 線網絡與體完整化),不要要求使用者重寫全部。**保留原文件作為入口,新建立的點線面體是另一層結構**。

### 情境 C:解決特定卡關

使用者在某個領域有具體困惑,例如「我讀了很多但記不住」「我有很多筆記但用不上」「我感覺學了很多但沒整體感」「我懂但不會做」。

先確認使用者卡在哪一層:

- **點層卡關**:概念不熟、定義混亂、來源混雜 → 引導用 6 欄位重寫關鍵點
- **線層卡關**:概念之間連不起來 → 用 6 種線分類,找對立線、類比線、依賴鏈
- **面層卡關**:沒有整體感 → 用 5 個問題重新組織各個模組
- **體層卡關**(最常見、最隱性):**「我懂但不會做」是體層卡關的典型症狀**。引導用 7 個問題建構系統觀

對症下藥,不要每次都把完整流程套上去。

## 各層次的產出規格

### 點:六欄位結構

每個點的標準格式:

```markdown
# [精確、領域公認的名詞]

> **核心主張**:[一句論斷式描述,當作副標題]

## 來源
- 作者: [姓名]
- 年份: [YYYY]
- 出處: [期刊/會議/書名]
- 連結: [URL]

## 目的
這個概念在試圖回答什麼問題。1–2 句。

## 核心主張(展開)
完整論述(扣住副標題)。3–5 句。

## 方法
用什麼方式達成。技術/實驗/論證的關鍵。3–5 句。

## 發現
具體得到什麼結果。可包含關鍵數字、對照、效果。

## 啟發
- 被誰啟發: [前人點連結]
- 啟發了誰: [後人點連結](隨時間補)

## 相關
[雙向連結:涉及哪些線、屬於哪個面]
```

**標題用名詞、副標題用主張**——這樣後面的線、面、體才能精準引用。對照範例:

| ❌ 不要(整句當標題) | ✅ 採用(名詞標題 + 主張副標題) | 為什麼 |
|---|---|---|
| `BERT 的 80/10/10 mask 策略是為了消除 [MASK] 的訓練/推論差距` | 標題: `BERT`<br>副標題: 〝80/10/10 mask 策略是為了消除 [MASK] 的訓練/推論差距〞 | 線/面/體可直接寫 `[[BERT]]` |
| `Encoder-only 在 ~1B 參數附近 plateau,這是它退場的根因` | 標題: `Encoder-only`<br>副標題: 〝在 ~1B 參數附近 plateau,這是它退場的根因〞 | 一個概念只有一個節點,不會分裂 |
| `Fine-grained MoE 是 2024 後 MoE 新共識` | 標題: `Fine-grained MoE`<br>副標題: 〝細粒度 expert + shared expert 是 2024 後 MoE 新共識〞 | 主張可隨理解更新,標題不變 |
| `RoPE 透過旋轉 Q/K 編碼相對位置` | 標題: `Rotary Position Embedding (RoPE)`<br>副標題: 〝透過旋轉 Q/K 自動編碼相對位置〞 | 名詞用領域公認術語(全稱+縮寫) |
| `MLA 把 KV cache 壓到 latent space` | 標題: `Multi-head Latent Attention (MLA)`<br>副標題: 〝把 KV cache 壓到 latent space,比 GQA 再省 50%〞 | 引用時可直接寫 `[[MLA]]` |

**重點**:同一個概念的多個面向(例如 BERT 的 mask 策略、NSP 設計、tokenizer 選擇)若都重要到值得獨立成點,**創新的名詞節點**(`BERT MLM Strategy`、`BERT NSP`...),不是給同一個 `BERT` 標題寫不同的論斷。「一個概念,一個名詞,一個節點」是這個系統的鐵律。

**選擇名詞的三個標準**:
1. **領域公認**:這個名詞在該領域已經穩定通用(教科書、review paper、技術文件中常見)
2. **精確**:能唯一指認這個概念,不會跟其他混淆(必要時用全稱 + 縮寫,例如 `Multi-head Latent Attention (MLA)`)
3. **穩定**:即使你的理解進展,這個名詞仍指同一個東西(主張可以改,名詞不該改)

**遇到沒有公認名詞的概念怎麼辦?**

- **借用最接近的學術術語**:即使不完美,優先用領域內最常見的講法
- **造一個簡短描述性名詞短語**(2–4 個字),不要用整句:`✅ KV cache 壓縮` `❌ 透過減少 K/V 頭數來節省 KV cache`
- **若是自創的合成概念**,在標題後標註 `(本人合成)`,例如 `LLM-to-EEG 配方移植 (本人合成)`,讓未來的你和他人知道這不是領域既有術語

**6 欄位是底線,不是上限**。寧可寫「不適用」也別省略。對非論文來源(書、影片、自己的想法),欄位精神不變,具體填寫適度調整(例如書沒有「方法」就寫「論證方式」)。

### 線:六種關係類型

**1. 因果關係:A 導致 B**
範例:「Chinchilla (2022) 揭露 GPT-3 under-trained → 訓練 budget 重寫 → Llama 用更多 tokens 訓更小模型」

**2. 流程關係(演化):A → A' → A''**
範例:MoE 演化 GShard → Switch → GLaM → Mixtral → DeepSeek-V3。寫成「[主題] 演進史」單張筆記,每步說明前一步限制 + 此步改良。**比讀十篇個別論文有效**。

**3. 層級關係:A is-a / part-of B**
範例:「GQA 是 attention sharing 的一種 → attention sharing 屬於 KV cache 壓縮策略 → KV cache 壓縮屬於推論優化」。用來建立分類學、組成關係。

**4. 對比關係(對立)— 最有營養的地方**
範例:Llama 3 (dense + GQA) vs DeepSeek-V3 (MoE + MLA)。獨立成「Debate: [問題]」筆記,把雙方論點、證據、限制條件並列。**爭論發生的地方就是領域的關鍵分歧點**。

**5. 依賴關係:A 需要 B 才能成立**
範例:「FlashAttention 依賴特定 GPU 架構(SRAM 容量)」「RLVR 依賴可驗證獎勵函數」。用來梳理前置知識/技術依賴鏈。建構「體」時,依賴關係決定模組順序。

**6. 類比關係(跨域同構)— 最被低估的金礦**
範例:「BERT MLM ≅ MAE patch reconstruction ≅ LaBraM VQ token MLM」。寫成〈[結構名] 跨域實例〉的元卡片。這是 Munger latticework 在使用者領域的具體呈現,也是後面建構跨域「體」的素材。

每張點至少嘗試標出涉及哪幾條線。對立線與類比線在重構材料時要刻意找,因為它們最常被原始材料隱藏。

### 面:2D 模組的設計

每個面對應一張 MOC,結構回答 5 個問題:

```markdown
# [模組名稱] MOC

## 1. 解決什麼問題?
這個模組存在的目的、它在領域中的角色。1–2 段。

## 2. 核心概念有哪些?
[連結到關鍵點(permanent notes)]

## 3. 概念之間的關係
[標出本模組內主要的線:演化、對立、依賴、層級等]

## 4. 常用方法
本模組標準的方法、技術、做法。新人該學會的「招式」。

## 5. 常見錯誤
新手或外行容易踩的坑、誤解、過時做法。
```

一個領域通常需要 **4–7 個面**。少於 4 通常切太粗,多於 7 通常切太細。

**第 5 個問題(常見錯誤)很關鍵**——它把面從「教科書式描述」升級為「實戰指引」。沒有「常見錯誤」的面是不完整的。

### 體:3D 系統的設計

頂層的「體」筆記,結構回答 7 個問題:

```markdown
# [領域] 系統 MOC

## 1. 核心目標
這個領域要解決的最終問題是什麼。一句話。

## 2. 主要模組(面)
- 模組 A: [連結到面 A 的 MOC]
- 模組 B: ...
[列出 4–7 個]

## 3. 模組順序(前置 vs 後置)
依賴關係圖,例如:
資料 → 預訓練 → 後訓練 → 評估
            ↑              ↓
            └──────────────┘ (回饋)

## 4. 各模組 I/O
| 模組 | 輸入 | 輸出 |
|---|---|---|
| 預訓練 | 大規模 tokens | base model |
| SFT | base model + 指令資料 | aligned model |
| ...

## 5. 模組間影響
- 模組 A 的決策如何改變模組 B 的選擇
- 跨模組的權衡(trade-off)

## 6. 回饋循環
- 評估結果 → 修改架構/資料配方 → 重新訓練
- 後訓練發現 → 改變預訓練資料策略
[這是體最有 3D 特性的地方——靜態的面看不到]

## 7. 解決真實問題
- 純應用:本領域內的標準應用場景
- 跨域應用:把這套系統當工具,套用到別的領域(體的最強形態)
```

**體 = 系統觀**。當使用者能畫出這 7 個面向,他就不只是「懂這個領域」,而是「能操作這個領域」。

**體的特殊形態:跨領域整合**。如果使用者有獨特的跨域組合(例如 LLM + EEG、商業 + 心理學、生物 + 工程),頂層體 MOC 應該包含三個額外連結:
- **借鑑映射**:從 A 領域借模式到 B 領域(對照表)
- **結構同構**:發現跨域相同結構(類比線的元卡片集)
- **缺口論證**:發現別人看不到的縫隙

## 輸出形式

### 預設:對話內分析

像諮詢專家一樣,直接在對話中產出結構化的分析。**這是預設模式**。

對話內分析的標準結構:
1. **診斷**(1–2 段,要尖銳具體)
2. **點**:列出建議重整的 20–40 個關鍵點(**標題用名詞、可選擇加副標題說明主張**;若材料規模大,挑 1–2 個代表示範 6 欄位完整長相)
3. **線**:六種關係的具體實例,每種至少 2 個。**引用點時用名詞,不要用論斷句**——這樣使用者看出 6 種線怎麼穿過同一批點
4. **面**:建議的 4–7 個模組,每個用 5 個問題填寫(可簡寫,給骨架)。**模組裡列點時用名詞**
5. **體**:用 7 個問題建構系統觀(這是輸出的高潮)。**模組依賴圖、I/O 表都用名詞引用點**
6. **執行建議**(三波)
7. 結尾邀請深入(「要不要針對 X 示範?」)

### 選用:檔案產出

只有當使用者**明確要求**「幫我做成檔案」「產出 Obsidian 結構」「給我 markdown 檔」時,才產出檔案。檔案結構:

```
output/
├── 00-Inbox/
├── 10-Literature/      # 6 欄位點筆記放這(來源綁定)
├── 20-Permanent/       # 抽象/合成的概念點
├── 30-Planes/          # 4-7 個面 MOC
├── 40-Body/            # 頂層體 MOC + 系統圖
└── README.md           # 入口導覽
```

每個檔案遵循前述規格。產出後用 `present_files` 讓使用者下載。

## 關鍵原則

**1. 診斷先於方案**。沒有診斷,使用者不知道為什麼要重構。診斷要尖銳、具體、有觀點。

**2. 不要把所有概念都升級為點**。挑最有價值的 20–40 個示範,讓使用者學會方法後自己擴展。**完整性是建立系統的敵人**。

**3. 對立線與類比線是最有營養的**。原始材料常常只列共識、不列爭議,重構者要主動挖。

**4. 體不是錦上添花,是核心成果**。很多人停在面的層次就以為自己懂了。引導使用者回答 7 個體問題,尤其是「回饋循環」和「真實問題應用」——這兩個問題揭露使用者的真實掌握度。

**5. 6 欄位是點的底線**。沒有來源就不可信、沒有「啟發」就看不到源流、沒有「發現」就不知道貢獻。要嚴格。

**6. 標題用名詞,副標題用主張**。標題必須是領域公認的精確名詞(穩定、可重複使用、可被線/面/體乾淨引用);論斷式描述放在副標題或「核心主張」欄位中。檢查每個建議的點標題,確保是名詞或名詞短語,不是整句話。沒有公認名詞時,借用最接近的學術術語或造一個簡短描述性短語(2–4 字),自創概念標註 `(本人合成)`。

**7. 跨域整合是體的最強應用,不是體的全部**。如果使用者沒有跨域組合,純粹的單領域體也很有價值——別硬塞跨域。

**8. 三波執行**。永遠給「第一週做什麼、接下來幾週做什麼、長期做什麼」的具體計畫,不要只給抽象方法論。

**9. 保留原始材料**。新建的知識系統是另一層結構,跟原文件互補,不取代。

## 反模式(避免)

❌ 把所有概念都升級為點(膨脹失焦)
❌ 6 欄位填一半就交差(失去溯源價值)
❌ 線只有 1–2 種(通常缺對立線、類比線、依賴線)
❌ 面停在「列出概念」,沒有「常用方法」「常見錯誤」(失去實戰價值)
❌ **沒有體,只有面**(最常見、最致命——使用者誤以為已經掌握領域)
❌ 體缺「回饋循環」「真實問題應用」(系統觀不完整)
❌ 跨域整合硬塞給沒有跨域組合的使用者
❌ 標題用論斷句而非名詞(讓引用變冗長、線/面/體無法精準指認)
❌ 要求使用者重寫全部(門檻過高,放棄率高)
❌ 整潔強迫症(整齊的系統往往是死的)

## 範例:應用到 LLM Pretraining 整合筆記

當使用者上傳一份 1700 行的 LLM 領域整合筆記,合適的回應結構:

### 診斷
這是教科書式整合,完整但線性。**最大問題是停在面的層次,沒有體**——讀者能解釋每個概念,但建構不出「LLM 是個會運作的系統」的整體圖像。次要問題:概念嵌在章節裡無法獨立引用、線是隱性的、6 欄位來源結構缺失。

### 點:用 6 欄位整理 30 個關鍵點(範例 1 個)

```
# DeepSeekMoE (Fine-grained MoE with Shared Expert)

> 核心主張:細粒度 expert(256 routed)+ 1 個 always-on shared expert,
> 是 2024 後 MoE 的新共識,能在同樣激活參數下顯著提升能力。

來源
- 作者: DeepSeek Team
- 年份: 2024
- 出處: DeepSeek-V3 Technical Report
- 連結: arXiv:2412.19437

目的
解決傳統 MoE(Mixtral-style 8 experts × 7B)的兩個問題:
expert 粒度太粗導致專業化不足、缺 shared expert 導致共識知識重複。

核心主張(展開)
把 expert 切細到 256 個 routed + 1 個 always-on shared,
top-8 routing 配 loss-free dynamic bias 平衡負載,
能在 37B 激活下達到 dense 405B 的能力水準。

方法
256 routed + 1 shared, top-8 routing, sigmoid gating, 
loss-free dynamic bias load balancing(取代 aux loss)。

發現
671B 總 / 37B 激活,效果對標 Llama-3-405B dense,訓練成本顯著低。

啟發
- 被啟發: [[GShard]], [[Switch Transformer]], [[Mixtral]] 的 MoE 設計線
- 啟發了: [[Qwen 3 MoE]] (235B/22B, 128+1 shared) 採類似設計
```

(其他 29 個點僅列名詞標題清單,如 `MLA`、`Grouped-Query Attention`、`RoPE with ABF`、`Chinchilla Scaling Law`、`RLVR`、`GRPO` 等)

### 線:六種關係的具體實例(注意引用都是名詞)

**因果**:[[Chinchilla Scaling Law]] → 訓練 budget 重寫 → [[Llama 2]] 用更多 tokens 訓更小模型
**演化**:[[GShard]] → [[Switch Transformer]] → [[GLaM]] → [[Mixtral]] → [[DeepSeekMoE]]
**層級**:[[GQA]] / [[MLA]] / [[MQA]] 都是 [[Attention Sharing]] 的子類型
**對立**:[[Llama 3]] (dense + GQA) vs [[DeepSeek-V3]] (MoE + MLA)
**依賴**:[[RLVR]] 依賴 [[Verifiable Rewards]] → 數學/代碼比寫作更早突破
**類比**:[[BERT MLM]] ≅ [[MAE]] patch reconstruction ≅ [[LaBraM]] VQ token MLM

(對比論斷式引用會變成:〈Fine-grained MoE 是 2024 後共識〉演化自〈Mixtral 把 MoE 帶回主流〉——冗長且難重複使用。名詞引用乾淨許多。)

### 面:5 個 2D 模組(每個用 5 問題填)

- **資料工程模組**([[C4]] → [[The Pile]] → [[FineWeb]] → 合成資料)
- **模型架構模組**(decoder-only + [[GQA]]/[[MLA]] + [[RoPE]] + [[SwiGLU]] + [[MoE]])
- **訓練方法論模組**([[Chinchilla Scaling Law]] + 多階段排程 + [[FP8 Training]])
- **後訓練模組**([[SFT]] + [[DPO]] + [[RLHF]] + [[RLVR]] + [[GRPO]])
- **評估方法論模組**([[lm-evaluation-harness]] + [[Chatbot Arena]] + [[LiveBench]])

(每個面用 5 問題填,範例略)

### 體:用 7 問題建構 LLM 系統觀

1. **核心目標**:用大規模文本訓練出能解決開放任務的通用模型,並對齊到能與人協作。

2. **主要模組**:資料工程 / 架構 / 訓練 / 後訓練 / 評估(5 個面)

3. **模組順序**:
   ```
   資料 → 架構選擇 → 預訓練 → 中期訓練 → 退火 → SFT → DPO → RLVR → 評估
                                                                      ↓
                                  ┌───────────────回饋────────────────┘
                                  ↓
   (改架構 / 改資料配方 / 改後訓練配方)
   ```

4. **各模組 I/O**:
   - 預訓練:tokens → base model
   - SFT:base + 指令資料 → aligned model
   - RLVR:aligned + 可驗證獎勵 → reasoning model
   - 評估:任一模型 → 能力分數 + 弱點報告

5. **模組間影響**:
   - 評估結果 → 架構決策(encoder-only 1B plateau 推動轉向 decoder-only)
   - 資料品質 → 模型能力(2023 後 data 取代 architecture 成為主槓桿)
   - 後訓練可達成的提升 → 預訓練 base 該保留什麼能力

6. **回饋循環**(這是 3D 的精髓):
   - **Self-play / RLVR 創造資料 → 改進模型 → 產生更好資料**(R1 的核心循環)
   - **Eval 揭露 contamination → 修改 benchmark 設計 → LiveBench 滾動更新**
   - **能力評估反推架構**(如 long-context eval → 推動 RoPE extension 研究)

7. **真實問題應用**:
   - **純應用**:chatbot、coding agent、search、文檔處理
   - **跨域應用(使用者的獨特角度)**:把這整套系統的方法論套到 EEG 領域 → 這就是 GAP_001 的本質。EEG 目前只有「自監督預訓練」這一個模組,後面 4 個模組(訓練配方、後訓練、RLVR、評估方法論)幾乎空白。**使用者的研究就是把 LLM 的「體」當工具,去填 EEG 的缺口**。

### 執行建議(三波)

- **第一波(1 週)**:寫頂層體 MOC 骨架(7 問題各填一段),把 5 個面的 MOC 留空殼用連結串起來
- **第二波(2–3 週)**:用 6 欄位整理 15 個最關鍵的點;每個面填完 5 個問題
- **第三波(持續)**:建立 6 種線的網絡;完整化體的回饋循環與跨域應用論證

---

這個範例展示診斷的尖銳度、點的 6 欄位完整度、線的 6 類覆蓋、面的 5 問題嚴謹度、體的 7 問題系統觀,以及跨域整合作為「體最強形態」的位置。**應作為輸出品質的標竿**。
