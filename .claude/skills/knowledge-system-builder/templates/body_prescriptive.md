---
schema_version: "1.0"
id: B9{N}_{Programme}
type: body
name: "{Programme Name}"
description: "{個人計畫一句話}"

# === 三層 Tag ===
asjc: []
tags: []
domain: []

# === 生命週期 ===
status: draft
created: YYYY-MM-DD
updated: YYYY-MM-DD

# === Body 專屬 ===
body_role: prescriptive  # prescriptive(主觀計畫)
modules: []
feedback_loops: []
based_on: []             # 基於的 descriptive Body(如 [B01_LLM_Training_System, B04_LEM_System])

# === 跨層連結 ===
related_planes: []
related_body: []
---

# Body B9{N}: {Programme Name}(個人計畫)

> **角色**:prescriptive — 主觀的個人研究計畫 / roadmap
> **基於**:[[B{NN}_{Domain}_System]](客觀重建版本)
> **執行期間**:YYYY-MM 到 YYYY-MM

---

## 計畫目標

**一句話**:{這個 programme 想達成什麼?}

**為什麼這值得做**:{研究價值 / 實務價值 / 跨域貢獻}

**不做什麼**(明確劃界):{什麼超出計畫範圍}

---

## Q1. 計畫核心目標(主觀)

{對照 descriptive Body Q1 的「客觀領域目標」,我這個個人計畫的主觀切入點是什麼?}

---

## Q2. 主要工作項

| 工作項 | 對應 Plane | 預期產出 | 優先級 |
|---|---|---|---|
| 工作項 1 | [[F{NN}]] | {paper / patent / tool} | P0 / P1 / P2 |
| ... | ... | ... | ... |

---

## Q3. 前置 / 後置(時程)

| 階段 | 內容 | 前置依賴 | 預估時間 | 里程碑 |
|---|---|---|---|---|
| Phase 1 | ... | (無) | N 個月 | M1 |
| Phase 2 | ... | M1 | N 個月 | M2 |
| ... | ... | ... | ... | ... |

---

## Q4. 每階段 I/O

| 階段 | Input(我需要什麼?) | Output(我會產出什麼?) |
|---|---|---|
| Phase 1 | ... | ... |
| ... | ... | ... |

---

## Q5. 階段間互相影響

{Phase X 的決策如何影響 Phase Y?}

---

## Q6. 回饋循環(我會收到什麼信號?如何調整?)

{執行中如何知道走偏?}

- **信號 1**:{什麼觀察到表示順利 / 不順利}
- **信號 2**:...

**調整規則**:{看到什麼信號要怎麼變更計畫}

---

## Q7. 解決什麼真實問題?

{這個計畫完成後,能讓誰受益?哪一類問題從此可解?}

---

## 風險與替代路徑

| 風險 | 影響 | 緩解 / 替代路徑 |
|---|---|---|
| ... | ... | ... |

---

## 連到的 Outputs

- **預期論文**:`50_Output/Papers/...`
- **預期計畫提案**:`50_Output/Proposals/...`
- **預期專利**:`50_Output/Patents/...`
- **預期演講 / 書**:`50_Output/Talks/...` / `50_Output/Books/...`

---

<!--
撰寫要點:
1. body_role: prescriptive 表示這是主觀的個人計畫,跟 descriptive Body 配對
2. ID 用 B9x(B91-B99),跟 B0n descriptive 區隔
3. based_on 必填——指向你計畫所依據的客觀 Body
4. Q6 回饋循環 + Q7 真實問題是計畫成不成的關鍵,務必寫具體
5. 詳見 _META.md §1.5 與 SKILL.md「體:3D 系統的設計」
-->
