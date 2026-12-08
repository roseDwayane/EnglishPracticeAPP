# Step 6 — Iteration Cadence（PDF Reading Notes Extractor）

> **單人 L0 專案之「敏捷儀式」必須瘦身**：無 standup（無人聽）、無 sprint demo（無外部 stakeholder）；改以可在 git / 本機自我驗證的 hook 取代社交儀式。
> 本份文件補充 `step6_sprint_plan.md` 之「事件節奏」維度。

---

## 一、每 Sprint 之 4 個固定 hook

| Hook | 時點 | 動作 | 預期產出 | 對應 step4 DoD |
|---|---|---|---|---|
| **Sprint Kickoff** | Sprint 開始日 | 開 `sprint_N_log.md`，列出本 sprint 入選 story、寫下風險清單 | sprint backlog 凍結 | INVEST ≥ 90% sign-off |
| **Mid-sprint Pulse** | Sprint 第 5 個工作日 | 對 backlog 重估剩餘工作量；若 > 130% 原估，立刻砍 scope（移到下一 sprint）| 砍 scope 紀錄（若有） | E ≥ 3 持續成立 |
| **Sprint Review (Self)** | Sprint 結束日 | 跑 `pytest -q` + 跑端到端 1 篇 PDF + 自我 review 3 條 checklist（依賴方向 / 命名 / docstring）| pytest 紀錄 + commit 自我 review 留 git note | step4 「PI 自我 review 3 點過關」 |
| **Sprint Retro (Self)** | Sprint 結束日 | 在 `sprint_N_log.md` 寫 3 行：做對什麼 / 沒做完什麼 / 下 sprint 微調 | retro 條目 | — |

> 上述 4 個 hook 全部由 PI 自己完成，總時間 < 2 小時 / sprint，避免 ceremony bloat。

---

## 二、Feedback Loops

### 2.1 BDD 通過率 feedback（每 sprint 量測）

| 指標 | 量測方式 | 行動閾值 |
|---|---|---|
| 本 sprint 新增 scenario 通過率 | sprint 結束日跑 acceptance test | 100% 才能宣告 sprint 達標；< 100% 則該 story 滾入下 sprint |
| 累積 scenario 通過率（regression）| 全部 acceptance test 一起跑 | ≥ 90% 才能 release；本期 4 個 scenario 故閾值即 4/4 |

### 2.2 User Feedback channel

| Channel | 對象 | 節奏 |
|---|---|---|
| **PI 自我 dogfood** | PI 自己（B_pdf_extractor 之研究者）| 每 sprint 末用工具處理 1 篇真實 PDF 並讀產出 markdown |
| **無外部 user**（L0 階段） | — | 不做 user interview；T1.5（壽命 ≥ 6 個月或被外部使用）觸發後才補 |

> dogfood 是本 L0 專案的唯一 user feedback 來源；產出之 markdown 不滿意（abstract 截斷、figure 漏抓、template 醜）即視為 backlog item，下 sprint 排入。

### 2.3 Backlog 調整規則

| 情境 | 動作 |
|---|---|
| dogfood 發現新 pain point（如 reference section 也想抽）| 寫成 candidate story，**不**插入本 sprint；下 sprint kickoff 再評估 INVEST |
| 既有 story 之 acceptance test 退步 | 立刻插入本 sprint hotfix（regression 為最高優先）|
| 既有 sprint 估錯 > 130% | 砍 scope 至下 sprint；**不**加班、**不**省測試 |
| ground-truth PDF 集合需擴充 | 必須在新 sprint kickoff 凍結，不在 sprint 中途換 fixture |

---

## 三、Definition of Sprint Done（每 sprint 共用閾值）

完成下列**全部** 6 點才可宣告 sprint 達標：

1. 本 sprint 入選 story 之 acceptance test 全綠
2. 既有 story 之 acceptance test **無 regression**（全綠不退步）
3. Domain 層 unit test 覆蓋率 ≥ 80%（依本 sprint 新增 domain code 範圍）
4. `ruff check` 0 error、`pytest -q` 全綠
5. `sprint_N_log.md` 已寫 kickoff / mid-pulse / review / retro 4 段
6. dogfood：本 sprint 結束日用工具跑通至少 1 篇真實 PDF（即使是 PoC 階段也至少跑單欄）

---

## 四、Iteration Length 之選擇理由

| 候選 | 取捨 | 結論 |
|---|---|---|
| 1 週 / sprint | 太短：S1, S2 之雙欄 PoC 一週做不完，會被迫拆 task 而非 story | ❌ |
| 2 週 / sprint | 剛好：5 個 sprint × 2 週 = 10 週，落在 3 個月 budget 內留 2 週緩衝 | ✅ |
| 3 週 / sprint | 太長：單人專案 mid-sprint pulse 失準風險變大；feedback loop 變慢 | ❌ |
| 4 週（月）/ sprint | 與「2 個月有效開發」太接近，無法做 retro | ❌ |

---

## 五、什麼條件下要重訂 cadence？

| 訊號 | 觸發動作 |
|---|---|
| 連續 2 sprint scope 砍超過 30% | 重估 story 大小（可能要拆 story）；重跑 `implement-userstory` |
| 連續 2 sprint 出現新增依賴或 BC | step3 升級至 L1；同步重跑 Step 6 |
| 團隊規模 ≥ 2 人 | 加入 standup + PR review；本份 cadence 失效，需重訂 |
| 有外部使用者持續匯報 bug | 加入 issue triage hook；可能要縮短 sprint 至 1 週做 hotfix loop |

> 這 4 個訊號與 step3 § Phase F、step4 § 四之 L0 → L1 升級條件一致。

---

## 附錄 — Step 6 cadence self-scan

- 所有 hook 均可由單人本機完成，無「假裝有 reviewer」之 ceremony
- 所有 DoD 閾值來自 step4 健康度指標或 step1 story scenarios，無新編造閾值
- BDD 通過率、dogfood、backlog 調整三條 feedback loop 皆有明確觸發條件與行動
- 結論：本步驟無新增 `_unsupported_claims.md` 條目
