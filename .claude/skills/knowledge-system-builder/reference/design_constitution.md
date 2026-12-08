---
schema_version: "1.0"
type: meta
name: Knowledge System — Design Constitution
description: 知識系統的設計憲法。記錄四層架構、Frontmatter schema、Tag 系統、生命週期、三種使用模式與演化策略。本文件是所有後續 Skill / Hook / MCP / Subagent 的真相來源。
status: stable
created: 2026-05-04
updated: 2026-05-18
upstream_from: LargeEEGModel_UnifiedArch/10_Knowledge/_META.md
promoted_at: 2026-05-18
---

# 知識系統設計憲法

> **本檔是 `knowledge-system-builder` skill 的 reference**，源自 LEM (LargeEEGModel_UnifiedArch) 衛星專案 `10_Knowledge/_META.md` 的實戰沉澱（截至 2026-05-18, v1.7）。
>
> 任何衛星專案在使用 `knowledge-system-builder` skill 時，這份憲法是真相來源。修改本文件的決策需慎重——它影響所有衛星專案的資料相容性。
>
> 演化由 LEM 主導：LEM 內 `_LAB.md` 中孵化滿 2 週的構想，畢業到 LEM 的 `_META.md` 後，**再同步上來這份檔案**（見章節 §9.5 與 SCHOLAR `CHANGELOG.md`）。

## 0. 基本理念

**目的**:把學術 + 工程 + 個人知識,組織成一個**可演化、可查詢、可生產**的統一知識系統。

**範圍**:從 LLM/LVM/LSM/LEM 等 AI 子領域,擴張到神經科學、信號處理、數學乃至個人興趣,皆收容於同一棵知識樹。

**設計原則**:
- **Schema 是設計出來的(穩定),Vocabulary 是長出來的(成長)**
- **形式跟著論證深度走,不跟關係類型走**
- **真相只能存在一個地方,索引由 Dataview 動態編譯**
- **點/線/面/體 對應圖論的 0-ary / 2-ary / n-ary / whole-graph,層級不可亂**

---

## 1. 四層架構:點 / 線 / 面 / 體

### 1.1 元數對應(graph-theoretic grounding)

| 層         | Arity       | 對應                     |
| --------- | ----------- | ---------------------- |
| 點 (Point) | 0-ary       | 圖論的 vertex             |
| 線 (Line)  | 2-ary       | 圖論的 edge               |
| 面 (Plane) | n-ary       | 圖論的 subgraph(內聚的子結構)   |
| 體 (Body)  | whole graph | 整個系統 + I/O + 邊界 + 回饋循環 |

**升格規則**:當你發現某個關係實際上是 ≥3 個點同時參與一個結構,它就該升格成 Plane,不該硬塞進 Line。

### 1.2 點(Point)— 6 個欄位

| 欄位   | 說明                    |
| ---- | --------------------- |
| 來源   | 作者、年份、出處、citation key |
| 目的   | 這個概念在試圖回答什麼問題         |
| 核心主張 | 一句話論斷(當下的核心觀點)        |
| 方法   | 用什麼方式達成               |
| 發現   | 具體得到什麼結果              |
| 啟發   | 被誰啟發 / 啟發了誰           |

**標題與副標題的分工**(關鍵設計):
- **標題** = 精確、領域公認的名詞(如 `Mixture-of-Experts`、`Chinchilla Scaling Law`)
- **副標題** = 該概念的核心主張(一句論斷式描述)

名詞穩定,主張可演化。標題作為錨點被線/面/體引用,主張可獨立修訂而不破壞引用網絡。

### 1.3 線(Line)— 6 種關係 + 形式經濟

| 關係類型           | 定義                  | 預設形式        | 為什麼       |
| -------------- | ------------------- | ----------- | --------- |
| 因果(causal)     | A 觸發 B 發生           | frontmatter | 個別實例多為事實型 |
| 演化(evolution)  | A → A' → A''(同血脈譜系) | 獨立卡(`E0x`)  | 譜系敘事需展開   |
| 層級(hierarchy)  | A is-a / part-of B  | frontmatter | 個別實例多為事實型 |
| 對立(debate)     | A vs B(在某維度競爭)      | 獨立卡(`D0x`)  | 衝突敘事需展開   |
| 依賴(dependency) | A 需要先有 B(學習/技術前置)   | frontmatter | 個別實例多為事實型 |
| 類比(analogy)    | A 與 B 在結構上同構        | 獨立卡(`A0x`)  | 跨域映射需展開   |

**升格規則**:任何關係實例,當論證需要 ≥3 段展開時,從 frontmatter 升格為獨立卡(命名繼承前綴:`L0x_*` 因果獨立卡、`H0x_*` 層級獨立卡、`Dep0x_*` 依賴獨立卡)。

### 1.4 面(Plane)— 5 個診斷問題

| Q   | 問題           |
| --- | ------------ |
| Q1  | 這個模組解決什麼問題?  |
| Q2  | 它包含哪些核心概念?   |
| Q3  | 這些概念之間有什麼關係? |
| Q4  | 這個模組有哪些常用方法? |
| Q5  | 這個模組常見錯誤是什麼? |

**面的角色**:平的、靜態的、停留在抽象理論層次。掌握一個面 = 能完整解釋某個理論模組。**論文靈感從面的 Q4 vs Q5 之間的張力來。**

### 1.5 體(Body)— 7 個診斷問題,兩種角色

| Q   | 問題             |
| --- | -------------- |
| Q1  | 領域核心目標是什麼?     |
| Q2  | 由哪些主要模組組成?     |
| Q3  | 哪些模組是前置,哪些是後置? |
| Q4  | 每個模組的輸入和輸出是什麼? |
| Q5  | 模組之間如何互相影響?    |
| Q6  | 系統有哪些回饋循環?     |
| Q7  | 如何用整個系統解決真實問題? |

**兩種角色**:

| 角色 | 命名規範 | 用途 |
|---|---|---|
| descriptive(客觀重建) | `B01-B0n` | 重建某領域的標準系統(教科書視角) |
| prescriptive(主觀計畫) | `B99` 或 `B9x` | 個人研究計畫、roadmap、行動方案 |

**體的角色**:3D、動態的、整合所有面。**研究計畫靈感從體的 Q3 / Q5 / Q6 / Q7 來。**

---

## 2. Frontmatter 規範

### 2.1 Canonical schema(所有卡片基底,共用)

```yaml
# === 結構性(必填) ===
schema_version: "1.0"            # 卡片遵循的 _META schema 版本(見 §9 演化策略)
id: P03_RoPE                     # 唯一 ID
type: point                      # point | line | plane | body | moc | template
name: Rotary Position Embedding
description: "(一行摘要)"

# === 三層 Tag(facet A/B/C) ===
asjc: [1702]                     # Scopus ASJC 4-digit codes
asjc_label: [AI]                 # 人類可讀備援
cpc: [G06N3/02]                  # CPC patent codes(Point/Plane 適用,**可選**:純理論卡可空 list)
cpc_label: [neural-network-systems]
tags: [LLM, position-encoding]   # 自由 vocab,定期 consolidate

# === 領域 / 主題(冗餘但便於閱讀) ===
domain: [AI]                     # 學科大類
field: [NLP, LLM]                # 論文領域

# === 生命週期 ===
status: stable                   # draft | wip | stable | deprecated
created: 2026-05-04              # **卡片在 KB 中被建立的日期**(非概念提出年份;概念年份用 `year` 欄位)
updated: 2026-05-04

# === 短句型關係(雙邊事實,Dataview 來源) ===
parent:                          # is-a 父類
parts: []                        # part-of 子件
depends_on: []                   # 學習/技術前置(演化前提:B 必須先存在/先被學會,A 才可能出現)
caused_by: []                    # 因果(被觸發:B 是因為 A 才出現)
causes: []                       # 因果(觸發了)
# 註:`depends_on` 與 `caused_by` 允許重疊 —— 同一個 target 可同時出現在兩欄。
#     典型情境:先有 A 才被發現 → 又因 A 才導致 B 被提出(既是前置也是觸發者)。
#     例:P14_Chinchilla 對 P13_Kaplan_Scaling_Law 同時是 depends_on 與 caused_by。

# === 跨層連結 ===
related_lines: []
related_planes: []
related_body: []
```

### 2.2 各層額外欄位

**Point**:
```yaml
source: SuEtAl2021               # citation key
year: 2021
claim_type: methodological       # theoretical | empirical | methodological | conceptual
```

**Line**:
```yaml
relation_type: analogy           # debate | evolution | analogy | causal | hierarchy | dependency
endpoints: [P03_RoPE, P22_YaRN]
debate_status: converged         # 只有 debate: open | partial | converged
```

**Plane**:
```yaml
member_points: [P01, P03, P04]
adjacent_planes: [F02, F04]
```

**Body**:
```yaml
body_role: descriptive           # descriptive | prescriptive
modules: [F01, F02, F03]
feedback_loops: []
```

---

## 3. Tag 系統:三層 facet

### 3.1 Facet A — 學術分類:Scopus ASJC

- **標準**:Scopus All Science Journal Classification(ASJC)4-digit
- **特性**:外部標準,**永不修改**
- **範圍**:27 大領域 × 約 334 個細分代碼
- **常用代碼摘錄**:
  - `1702` Artificial Intelligence
  - `1706` Computer Science Applications
  - `1707` Computer Vision and Pattern Recognition
  - `1711` Signal Processing
  - `2208` Electrical and Electronic Engineering
  - `2805` Cognitive Neuroscience
  - `2806` Developmental Neuroscience
  - `2700` General Medicine
- **完整列表**:每年從 SCImago / Elsevier 官網匯入

### 3.2 Facet B — 專利分類:CPC

- **標準**:Cooperative Patent Classification(CPC)
- **特性**:外部標準,**永不修改**
- **適用**:Point / Plane(技術特徵明確者)
- **必填性**:**可選欄位**——純理論卡 / 純觀察型卡(如 scaling law 類)可留空 list `[]`,不強制填最接近代碼
- **格式**:存葉節點代碼,如 `G06N3/02`(神經網路系統)
- **常用區段**:
  - `A` 人類必需品 / `G` 物理 / `H` 電學
  - `G06N` 基於特定計算模型的計算機系統
  - `G06N3/02` Neural networks
  - `G06N20/00` Machine learning

### 3.3 Facet C — 個人興趣 vocab

- **特性**:自由 vocab,**定期 consolidate**
- **頻率**:每 50–100 張新卡做一次 vocabulary cleanup
- **規則**:
  - 出現頻率 < 3 的 tag 提示合併(M1 audit hook 偵測)
  - 同義詞合併(如 `foundation-model` 與 `FM`)
  - 冗餘層級壓平(避免 `AI/architecture/transformer/encoder` 這種深巢)

### 3.4 為什麼三層分開不混?

- ASJC / CPC 是**外部標準**——存在的價值是讓你跟全世界共用語言(投稿、申請專利、跨機構 query)
- `tags` 是**你的私語言**——可演化、可隨時改名
- 混在同一個 `tags: []` 會讓清理時誤刪標準代碼

---

## 4. 頂層目錄

```
LargeEEGModel_UnifiedArch/
├── 20_Knowledge/                        ← 知識本身(博物館)
│   ├── _META.md                      ← 設計憲法(本文件)
│   ├── BLUEPRINT.md                  ← 工具鏈施工藍圖
│   ├── _MOC/                         ← 靜態策展視角
│   │   └── _adhoc/                   ← 動態查詢視角(可升格)
│   ├── 00-Templates/                 ← 卡片骨架(M0 寫)
│   ├── 10-Points/                    ← P0x_*.md
│   ├── 20-Lines/                     ← D/E/A/L/H/Dep 0x_*.md + _README.md
│   ├── 30-Planes/                    ← F0x_*.md + _README.md
│   └── 40-Body/                      ← B0x_*.md + _README.md
├── 50_Output/                          ← 知識的衍生作品(展品)
│   ├── Papers/
│   ├── Patents/
│   ├── Proposals/
│   ├── Books/
│   ├── Talks/
│   └── Drafts/                       ← Ideator 模式的中繼站
└── 10_Research/                         ← 研究專案(工地)
    └── 20260501_*/notes/...           ← 草稿、實驗記錄、PDF;成熟後 promote 到 20_Knowledge/
```

**三區分工**:
- **10_Research/ = 工地**:研究進行中的草稿、PDF、實驗記錄
- **20_Knowledge/ = 博物館**:已蒸餾的永久知識
- **50_Output/ = 展品**:從 20_Knowledge/ 派生的成品

---

## 5. 關係的真相位置(避免雙寫)

| 關係類型 | 真相位置 | 索引位置 |
|---|---|---|
| 雙邊短句事實(層級/依賴/短因果) | 個別 Point 的 frontmatter 欄位 | `20-Lines/_README.md` 用 Dataview 自動編譯 |
| 多步敘事 / 衝突論證 | 獨立 Line 卡 (`D/E/A/L/H/Dep 0x_*.md`) | 同上 |
| 整個 Plane 的所有點 | 各 Point 的 `related_planes` + Plane 的 `member_points`(雙向) | Plane 卡內手寫 narrative |

**禁止**:在 `_README.md` 裡手動維護點與點的關係表——所有 README 都是 auto-compiled view,不是 source of truth。

### 5.1 跨 KB 引用的處理(promotion-priority)

當卡片引用 `[[X]]` 但 X 尚未 promote 進 `20_Knowledge/` 時(例:仍在 10_Research/ 草稿或他處外部 KB),採 **promotion-priority** 策略:

- **接受 broken link 暫時存在**——validator 報為 W080 warning 而非 error
- 由 M5 `research-to-knowledge` promotion subagent 逐步把缺的卡搬進來,broken link 自然消失
- **不為「外部引用」開新欄位、不建 stub 卡**(避免雙寫真相、避免空殼)

理由:沒有東西是一次就完美的,階層式漸進收斂比一次到位更現實。若日後 M5 進度卡住,再評估是否升級為 `external_refs` frontmatter 欄位(見 `_LAB.md` 已淘汰段)。

---

## 6. 三種使用模式

### 6.1 閱讀模式(Reader)

- **輸入**:一個問題或主題
- **流程**:撈相關卡 → 用 `depends_on` 拓樸排序找最短學習路徑 → 標註必要前置 → 生成 ad-hoc MOC
- **輸出**:`20_Knowledge/_MOC/_adhoc/<timestamp>_<topic>.md`(可升格成靜態 MOC)
- **典型 prompt**:「我想搞懂 RLVR,給我一條閱讀路徑」

### 6.2 靈感模式(Ideator)

- **輸入**:一個粗糙靈感
- **流程**:匹配最近的 Plane(這個靈感解哪個 Q5 錯誤?)→ 撈支持的 Points + Lines → 找對立的 Debates → 找類比啟發 → 生成結構化論證骨架
- **輸出**:`50_Output/Drafts/<timestamp>_<idea>.md`(可升格為 Paper / Proposal / Patent / 觸發 10_Research/\<topic>/)
- **典型 prompt**:「我想做 EEG × State-Space Model + self-distillation,幫我用 Knowledge Base, KB 把這個想法填出來」

### 6.3 輸出模式(Writer)

- **輸入**:目標 artifact 類型 + 主題 + 受眾
- **流程**:
  - **論文** → 拉一個 Plane 的 Q4 vs Q5 張力 + 引用相關 Points → `50_Output/Papers/`
  - **計畫** → 拉一個 Body 的回饋循環 + Q3 前置/後置 + Q7 真實問題 → `50_Output/Proposals/`
  - **專利** → 找 (Plane × Body) 交叉的 embodiment + 撈相關 CPC 找 prior art → `50_Output/Patents/`
  - **書** → 串多個 Planes,加敘事 → `50_Output/Books/`
  - **演講** → 從 Body 抽 3 個關鍵 Plane,加類比卡 → `50_Output/Talks/`
- **典型 prompt**:「用我的 LEM Body + F03 Data Engineering plane 寫一篇 ICML submission 的 introduction」

---

## 7. 生命週期:Research → Knowledge → Outputs

```
        ┌────────────┐    promote    ┌─────────────┐    derive    ┌──────────┐
        │  10_Research/ │ ────────────▶ │  20_Knowledge/ │ ───────────▶ │ 50_Output/ │
        │  (工地)    │                │  (博物館)    │              │ (展品)   │
        └────────────┘               └─────────────┘              └──────────┘
              ▲                            │                            │
              │   spawn new project        │      Ideator brainstorm    │
              └────────────────────────────┘────────────────────────────┘
                            (大 Draft 衍生新研究)
```

**晉升標準**(Research → Knowledge):由 M5 promotion subagent 強制檢查
- 概念已穩定(>1 篇來源支持)
- frontmatter 完整且通過 validator
- 至少 1 條外連(避免孤立卡)
- 標題用領域公認名詞,不是當下實驗代號

---

## 8. 命名與 ID 規範

| 層 | ID 格式 | 範例 |
|---|---|---|
| Point | `P\d{2,3}_<Name>` | `P03_RoPE.md` |
| Line — Debate | `D\d{2}_<Topic>` | `D01_Dense_vs_MoE.md` |
| Line — Evolution | `E\d{2}_<Topic>` | `E01_MoE_Lineage.md` |
| Line — Analogy | `A\d{2}_<Topic>` | `A01_LLM_to_EEG_Master_Map.md` |
| Line — Causal(獨立) | `L\d{2}_<Topic>` | `L01_Causal_Chains.md` |
| Plane | `F\d{2}_<Name>` | `F01_Architecture.md` |
| Body — descriptive | `B\d{2}_<Domain>_System` | `B01_LLM_Training_System.md` |
| Body — prescriptive | `B9\d_<Programme>` | `B99_Research_Programme_Roadmap.md` |
| Static MOC | `MOC_<Topic>` | `MOC_LLM_Pretraining_Path.md` |
| Adhoc MOC | `<YYYYMMDD>_<topic>` | `20260504_RLVR_reading_path.md` |
| Template | `<type>.md` | `point.md`, `body_descriptive.md` |

**名字部分**:用領域公認名詞,空格用 `_` 連接,避免縮寫(除非該縮寫是領域共識,如 `RoPE`、`MoE`、`RLHF`)。

---

## 9. 演化策略(Schema Evolution Policy)

> 這套系統設計時就假設「會被頻繁修改」。本節定義修改的分類、成本、紀律與安全網。所有對 `_META.md` 的修改皆遵循本節。

### 9.1 四類修改的成本

| 類型 | 例子 | 成本 | 影響 |
|---|---|---|---|
| **裝飾型** | 改章節順序、改欄位顯示名、補說明文字 | 幾乎零 | 只改 `_META.md` |
| **新增型** | 加新 tag 類別、加 frontmatter 新欄位、加新模板 | 低 | 加新欄位 + 預設值 |
| **重構型** | 改欄位名(如 `lineage` → `inspired_by`)、拆欄位、合併欄位 | 中 | 需 migration script |
| **結構型** | 新增第五層、改變關係 6 種、調整 ID 命名規則 | 高 | 全 KB 回溯影響 |

**經驗法則**:80% 的修改是裝飾型 + 新增型,基本沒成本;20% 才需儀式。

### 9.2 五個讓改動變便宜的機制

#### (1) `schema_version` 欄位

每張卡 frontmatter 都有 `schema_version`(預設 `"1.0"`)。重構時新卡用 `2.0`,舊卡保持 `1.0`,validator 按版本驗證。**不必一夜之間 migrate 全 KB**;舊卡可永久保留 v1.0。

#### (2) Migration scripts

`.claude/migrations/00x_*.py` — 冪等遷移腳本,從 vX.Y 自動轉 vX.Z。**M1.5 里程碑會建立 migration framework**(見 `BLUEPRINT.md §2.5`)。每個 migration 配對 inverse,可預演(`--dry-run`)。

#### (3) `CHANGELOG.md`

與 `_META.md` 並列。每次修改 `_META.md` 都在 `CHANGELOG.md` 記:**改了什麼、為什麼、影響哪些卡、要不要跑 migration**。半年後不會忘記為什麼某個欄位變現在這樣。

#### (4) 廢棄而非刪除

要移除欄位時,先標 `deprecated: true`,validator 改為警告而非錯誤。等 weekly audit 確認該欄位已無使用後才真正刪除。**避免硬中斷**——舊卡有寬限期。

#### (5) `_LAB.md` 實驗草地

所有「我突然想到」的小巧思先進 `_LAB.md`,可亂寫、改來改去、自相矛盾。經過 2-4 週冷卻、確認真要納入,才畢業到 `_META.md`(伴隨 `schema_version` bump + `CHANGELOG.md` 紀錄)。**減少對憲法的破壞性修改頻率**。

### 9.3 紀律階梯

儀式跟改動規模匹配,不過度也不不足。

| 改動類型 | 儀式 |
|---|---|
| **裝飾型** | 直接改 + commit message 即可 |
| **新增型** | 改 `_META` + 在 `CHANGELOG.md` 記一行 |
| **重構型** | 改 `_META` + bump `schema_version` + 寫 migration script + 跑 audit + 更新 templates |
| **結構型** | 先進 `_LAB.md` 冷卻 ≥2 週 + 升級至 `_META.md §10 開放議題` + 上面所有步驟 + 評估對 Skill / Hook / MCP / Subagent 的回溯影響 |

### 9.4 階段意識

KB 大小決定改動成本。系統自我穩定:KB 越大,改動越慎重;KB 越小,改動越自由。

| 階段 | 卡片數 | 改動策略 |
|---|---|---|
| **啟動期** | 0–50 | 大改可隨意,因為尚無歷史包袱 |
| **早期** | 50–500 | 重構需要 migration script,但成本仍低 |
| **中期** | 500–2000 | `schema_version` 開始發揮作用,部分舊卡可永久保 v1.0 |
| **晚期** | 2000+ | 結構型改動必須冷卻期 + 完整 migration test + 影響範圍評估 |

**現在 Cary 在啟動期,放手改**——錯了再改,沒人會痛。

### 9.5 _LAB → _META 畢業流程

1. 想法先寫進 `_LAB.md` 對應段落(可亂寫、可矛盾)
2. 至少 2 週冷卻後重新檢視,若仍認為有效:
3. 寫成完整提案放進 `_META.md §10 開放議題`
4. 評估改動類型(裝飾 / 新增 / 重構 / 結構)→ 對照 §9.3 選儀式
5. 走對應紀律階梯
6. 完成後從 `_LAB.md` 「待孵化」段移到「已畢業」段並在 `CHANGELOG.md` 記錄
7. 若評估後決定不採用,移到 `_LAB.md` 「已淘汰」段並寫明為什麼

---

## 10. 開放議題(待之後修訂)

> 本節列出已知但尚未決定的議題。任何修改先進 `_LAB.md`,經冷卻期升級到此處,再走 §9.3 紀律階梯。

- ASJC 完整代碼資料表的引入方式(M1 hook 需要查驗時)
- CPC 自動補全機制(M2 MCP 加 lookup tool)
- 個人興趣 vocab 的初始種子集(等卡片到 50+ 張時做第一次 consolidation)
- 三種使用模式之外是否有第四種(教學模式?反思模式?)
- Body 的 prescriptive 卡(B99)該不該也對應到 `50_Output/Proposals/`?

---

> **修訂歷史**
>
> - 2026-05-04 v1.0 初版定稿(Cary × Claude 討論共構),含 §9 演化策略
