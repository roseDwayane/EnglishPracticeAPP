---
name: coding-code
description: >-
  把 `30_Implement/<session>/` 已核准的工程 SPEC **一步步落地成可跑的程式碼**，輸出到
  `40_SourceCode/<session>/`，照規劃做、不重新規劃。規劃半邊（/implement，已完成）已經回答了
  「要做什麼」（user stories、Onion 分層、DDD、量化 DoD、sprint 排程）；本 skill 是執行半邊，
  以 sprint plan 為時間軸、**實際程式碼 + 測試為唯一真相**、帽子規則為護欄、Spec-Driven 三檔工作流
  （spec.md 人寫 / impl.py 生成 / test.py 驗收閘）為生成機制。Trigger 當使用者說「開始實作 / 寫 code /
  把 spec 落地 / build the system」「跑 sprint N / 做這個 sprint」「做 Story X / 實作 Story 1」
  「現在做到哪 / 進度 / status」「建骨架 / Onion bootstrap / Frame 定型 / 開始寫程式」
  「/coding code」「/coding-code」，或在任一 satellite repo 內要把已核准的 `30_Implement/` 規格
  轉成 `40_SourceCode/` 程式碼時。NOT for 規劃需求或架構（那是 /implement，已完成）、NOT for
  文獻研究（/research）、NOT for 寫論文（/journal）。
---

# coding-code — SCHOLAR 工程管線的執行官

把 `30_Implement/<session>/` 已核准的工程 SPEC **一步步執行完畢**，產出可跑的程式碼到 `40_SourceCode/<session>/`。規劃半邊（`/implement`）已經回答了「要做什麼」—— user stories、Onion 分層、DDD 模型、量化 DoD、sprint 排程都已落檔；本 skill 的工作只有一件：「**照著做、不偏離、每一步都過閘**」。

核心職責三件事，缺一不做下一步：
1. **戴對帽子** — 每個動作前確認當下該碰哪些資料夾（護欄，防架構漂移）。
2. **過對閘** — 每個 story 收口前跑既有 gate（import-linter / pytest / regen-diff），DoD 跑不過就是沒做完。
3. **守對齊** — 三合約（glossary ↔ domain class ↔ api schema）保持同步。

> **黃金原則：本 skill 只執行 spec，不發明 spec。** 任何「要寫什麼、放哪層、什麼算完成」一律回查真相來源鏈；**查不到就停下來問人，不自行決定**。

---

## 1. 真相來源鏈（Source of Truth）

依此優先序查證，**上游覆寫下游**。所有路徑相對於本次的 `30_Implement/<session>/`（§9 解析 session）：

| 順位 | 檔案 | 用途 |
|---|---|---|
| 入口 | `requirement_spec.md` | 總入口 + 追溯矩陣（story → layer → BC → SDLC → sprint → 知識卡）|
| 時間軸 | `step6_sprint_plan.md` | sprint 排程 + critical path + story 依賴圖 + 迭代節奏 |
| 驗收 | `step4_sdlc_dod.md` | 5 SDLC 階段 × deliverable × **量化 Definition-of-Done 門檻** |
| 架構 | `step2_architecture_layers.md` + `step2_dependency_check.md` | Onion 4 層**真實 module 命名** + 可/禁 import + 高風險 import 點 + Unplug Test |
| 領域 | `step3_ddd_model.md` | Bounded Context + Aggregate Root + Ubiquitous Language + Domain Event（演化等級 L0/L1/L2）|
| 鎖定 | `step0_implement_session.json` | `locked_decisions`、`current_step`、session 名稱 |
| 框架/測試 | `step2_framework_survey.md`、`step1_user_stories.md`、`step5_devops_strategy.md` | 主框架選定 + Story/BDD 原文 + 測試金字塔/CI/健康度指標 |

skill 自帶的 `references/` 是上述 spec 的 **「怎麼讀」查找指南**，不是新規格：對不上 spec 時一律以 spec 為準。本 skill 從不把任何 spec 字面值寫死進自己——所有 layer 名、DoD 門檻、sprint 內容都在執行當下從 spec 讀（晚綁定）。

---

## 2. 唯一真相原則：進度 = 程式碼 + 測試

**不維護任何 progress.json。** 「現在做到哪」一律從實際狀態反推 —— 因為文件可以說「做完了」而程式其實跑不過。

| 觀察到的實際狀態 | 推算 |
|---|---|
| `40_SourceCode/<session>/` 的 src dir 不存在 | 在 Sprint 1 之前 → 進入 **Onion Bootstrap**（§6）|
| 〈layer-name from step2〉的 interface/base 檔過 import-linter + Domain 單元測試全綠 | Frame 定型完成 |
| 某 `features/F00X/` 有 `spec.md`+`impl.py`+`test.py` 且 `pytest` 全綠 | 該 story 的開發階段 DoD（部分）達標 |
| `pytest --cov` per-context coverage ≥ 〈threshold from step4〉 | 該 context 的系統測試階段 DoD 達標 |
| import-linter 0 violations + regen-diff = 0 | 架構/生成碼漂移皆無 |
| 對照 `step6_sprint_plan.md`，找「**最後一個全綠 sprint** 的下一個」 | = 當前 sprint |

執行 `status` 時：**實際跑這些檢查**（或讀其最近一次 CI 輸出），再對 `step6_sprint_plan.md` 定位。不要憑記憶或文件聲稱判斷進度。

---

## 3. 帽子規則（護欄）

單人 + AI 開發，靠「同一時段只戴一頂帽子」防止寫 domain 時偷塞框架、寫 impl 時回頭改 story。完整對照表見 [references/hat-rules.md](references/hat-rules.md)。

| 帽子 | 允許動 | 嚴禁動 |
|---|---|---|
| **需求人 (Y)** | `features/F00X/story.md`、`acceptance.feature`、`done.md`、`domain-glossary.md` | `src/`、`tests/`、CI、`.importlinter` |
| **架構人 (X)** | Domain 層抽象契約（base/interface 檔）、`api-contracts/`、`docs/adr/`、`.importlinter` | 具體實作、業務邏輯內部、story |
| **開發者** | Application/Adapters/Frameworks 具體碼、`tests/unit/`、各 feature 的 `spec.md`/`impl.py`/`test.py` | story、分層規則（interface signature、`.importlinter`）|
| **過程人 (Z)** | `ops/`、CI 設定、`_sprint/<week>/metrics.md`、step definitions | story、domain 程式 |

**每次動檔前**：宣告「我現在戴 X 帽子」。若這次工作需要跨帽子的資料夾 → **停手，切帽子**（先回上游帽子更新合約，再回來）。每次 commit 前自檢:這些檔案是否都屬同一頂帽子，否則拆 commit。

**對 AI agent（你自己）的硬規則**：
- 戴**架構人**帽子時 → **拒絕在 Domain 抽象檔 import 任何 framework / 第三方 lib**，保持純 `abc.ABC` + `Protocol`。
- 戴**開發者**帽子時 → **拒絕改** `story.md` / `acceptance.feature` / interface signature / `.importlinter`。

---

## 4. 三指令工作流

使用者打 `/coding-code <subcommand>`（或自然語言觸發）。三個入口：

### 4.1 `status` — 我現在在哪、下一步做什麼

1. 跑 §2 的進度推算（掃 `40_SourceCode/<session>/` 的 src dir、跑 import-linter + pytest + regen-diff，或讀最近 CI 輸出）。
2. 對照 `step6_sprint_plan.md` 定位**當前 sprint**。
3. 回報：**當前 sprint / 已過 DoD / 未過 DoD / 下一個動作 + 該戴的帽子**。
4. 若 src dir 不存在 → 直接提議進入 Onion Bootstrap（§6）。

### 4.2 `sprint <N>` — 開/續一個 sprint

1. 從 `step6_sprint_plan.md` 讀 SN 的 **Context / Goal（demo-able）/ Stories**。
2. 把 SN 展開成：本 sprint 的 story 清單 + 每個 story 對應的 **DoD 條目（from `step4_sdlc_dod.md`）** + 該戴的**帽子序列**。
3. 確認 `step6_sprint_plan.md` 標的 **critical-path 前置依賴**已滿足；若前置未過，先回頭補。
4. 逐 story 進入 `story <id>` 流程。
5. sprint 收口：跑 §7 的 per-sprint 度量（讀 `step4`/`step5` 門檻），全綠才算 demo-able。

### 4.3 `story <id>` — 執行單一 story（核心循環）

對 Story `id`（或 UC）：

1. **讀規格**：從 `requirement_spec.md` 追溯矩陣 + `step1_user_stories.md` 拿到 story 的 User Story / BDD scenario / 主要落層 / BC / 對應 DoD id。
2. **戴帽子（需求人 Y）**：確認 `features/F00X/story.md` + `acceptance.feature` 存在且與 spec 一致；新名詞補進 `domain-glossary.md`。
3. **戴帽子（架構人 X）**：若需新的 Domain 契約或分層決策 → 在 〈layer-name from step2〉的 Domain 抽象檔鎖 signature + capability 旗標，必要時寫 ADR。**Domain 抽象檔保持純抽象（abc.ABC + Protocol），絕不 import 〈framework from step2_framework_survey〉**（step2_dependency_check 高風險點）。
4. **戴帽子（開發者）— Spec-Driven 三檔生成**（codegen 機制，完整流程見 [references/spec-driven-codegen.md](references/spec-driven-codegen.md)）：
   - `spec.md`（人寫 / 你協助）：架構規格 + 數學 + capability 宣告 → 落 **Domain 概念**。
   - `impl.py`（生成具體實作）→ 落 **Frameworks / 外層**。
   - `test.py`（驗收閘）→ shape / init / numerical 三類，比對 reference。
   - 生成重試上限**讀 spec（預設 3 次）**，逾次升級人工。
5. **收口 DoD**：跑該 story 在 [references/reading-the-spec.md](references/reading-the-spec.md) 對應的**每一條 DoD 檢查**（DoD id 來自 `step4_sdlc_dod.md`），逐條打勾。任一未過 → 回到對應帽子修，不得跳過。
6. **守合約**：跑 `scripts/check_contracts.py` 確認 glossary ↔ class ↔ schema 三方對齊（§8）。
7. **關卡（需求人）**：對 `features/F00X/done.md` 逐項驗收 → 關閉 story。

---

## 5. references 是「怎麼讀 spec」，不是 spec

| reference | 內容 | 對應 spec |
|---|---|---|
| [references/hat-rules.md](references/hat-rules.md) | 四帽完整 allowed/forbidden + 切帽流程 + commit 自檢 | 護欄機制（domain-independent）|
| [references/reading-the-spec.md](references/reading-the-spec.md) | 怎麼從 `step4`/`step5` 把每條 DoD 翻成可執行檢查 + per-sprint 度量讀法 | `step4_sdlc_dod.md` / `step5_devops_strategy.md` |
| [references/onion-bootstrap.md](references/onion-bootstrap.md) | 怎麼讀 `step2` 建 Onion 骨架 + `.importlinter` 寫法 + Frame DoD | `step2_architecture_layers.md` / `step2_dependency_check.md` |
| [references/spec-driven-codegen.md](references/spec-driven-codegen.md) | Spec-Driven 三檔（spec.md/impl.py/test.py）生成循環 + 重試上限 + regen-diff + 何時用三檔 vs 手寫 | codegen 機制（domain-independent）+ `step4_sdlc_dod.md` |

這些檔只描述**讀法與步驟**，不複製任何 spec 字面值；遇到衝突以 `30_Implement/<session>/` 的 spec 為準。

---

## 6. Onion Bootstrap（src dir 不存在 = Sprint 1 之前的 Frame 定型）

src dir 不存在 = 在 critical path 根之前。Frame 定型是「設計錯了全回頭」的節點（`step6_sprint_plan.md` 警語），**全程戴架構人帽子，純人寫（不走 AI 生成）**。

依 [references/onion-bootstrap.md](references/onion-bootstrap.md) 讀 `step2_architecture_layers.md` 建立 Onion 4 層骨架，重點：

- **Domain 層**：依 step2 的**真實 module 命名**建各 〈layer-name from step2〉的抽象契約檔（base/interface），宣告 step2/step3 要求的 capability 旗標與介面，**零第三方 import**（純 `abc.ABC` + `Protocol`）。
- **Composition root + schema**：依賴反轉邊界（registry/composition root）+ 領域資料結構（以 array-like `Protocol` 宣告，**絕不綁定具體 framework 型別**）。
- **import-linter**：建 `.importlinter`，把 `step2_dependency_check.md` 標的**高風險 import 點 / 依賴違規**寫成 layered contract（晚綁定：違規清單由 step2 提供）。
- **協作合約骨架**：`features/`、`domain-glossary.md`、`api-contracts/`、`docs/adr/`。

**Frame DoD**：所有 Domain 抽象檔可 import 且過 **Domain 純度測試**（零 mock、毫秒/秒級）；import-linter **0 違規**；**Unplug Test**（拔資料來源 / 拔 CLI / 拔框架推演下 Domain 0 改）通過。
> 這是 critical-path 根——「設計錯在這裡 = 全部重做」，務必先過 Frame DoD 再進 Sprint 1。

---

## 7. DoD 收口（用既有 gate，不重造工具）

每個 story / sprint 的「算不算完成」由 [references/reading-the-spec.md](references/reading-the-spec.md) 的可執行檢查決定，全部對回 `step4_sdlc_dod.md`。核心閘（門檻一律從 spec 讀）：

- **import-linter** → 依賴法則違規 = 0（≥1 即 fail）。
- **pytest** → BDD 全綠 + per-context Domain coverage ≥ 〈threshold from step4〉 + numerical 誤差達標（shape 相符 / round-trip / vs reference 等，門檻來自 step4 的 DoD id）。
- **regen-diff（generated-code --check）** → 已 commit 的生成碼重生 diff = 0，漂移即退出碼 ≠ 0。
- **健康度** → Domain 單元測試 full suite 達 `step5_devops_strategy.md` 標的時間上限且零 mock；CI 達 step5 的 PR-level 時間/DORA 指標。

**per-sprint 度量**：BDD 通過率 · per-context coverage（任一 < 門檻即警示）· regen-diff=0 · 測試金字塔各層各綠（Domain 純單元 / Application mocked / Adapter 整合 / Framework smoke，分層定義來自 step5）· 高風險 import 點 import-linter 持續守門。哪些值、哪些指標一律讀 `step4`/`step5`，不寫死。

---

## 8. 三合約守門（唯一自帶腳本）

協作只靠三份合約互鎖。其中 **glossary ↔ domain class ↔ api schema 三方名詞對齊**是 import-linter / pytest 未必涵蓋的，由本 skill 自帶腳本檢查：

```bash
python .claude/skills/coding-code/scripts/check_contracts.py \
    --glossary domain-glossary.md \
    --domain-src <src dir of 40_SourceCode/<session>/> \
    --api-contracts api-contracts/ \
    --output /tmp/coding_contracts.json
```

腳本讀 glossary 名詞、grep domain src 的 class 名、讀 `api-contracts/**` 的 schema 欄位，報出三者交叉不一致處（JSON to stdout）。任一名詞改名（如 `Foo`→`Bar`）三檔須同步,否則 DDD / API 合約 / CI 三邊撕裂。

其餘兩份合約沿用既有工具，skill 不重造：`acceptance.feature` 由 CI 跑、`api-contracts/` + 依賴法則由 import-linter 守。

---

## 9. Spec Hard Gate（執行前的硬閘）

**任何執行動作之前**，先驗證 spec 齊備並解析 session：

1. **掃 session**：列 `30_Implement/` 下的 session 目錄，讀各自的 `step0_implement_session.json`。
   - 0 個 session → **拒絕**，請使用者先跑 `/implement`。
   - ≥2 個且當前指令未指明 → **列出所有 session，問使用者要做哪一個**，不擅自挑。
2. **驗 spec 齊備**：選定 session 後，確認下列檔存在：
   `requirement_spec.md`、`step2_architecture_layers.md`、`step4_sdlc_dod.md`、`step6_sprint_plan.md`。
   任一缺 → **拒絕執行**，指回 `/implement` 補齊該步，不自行補寫規劃。
3. **解析輸出根**：`output_root = 40_SourceCode/<session>/`，其中 `<session>` **鏡射** `30_Implement/<session>/` 的目錄名（不存在則於 Onion Bootstrap 時建立）。

通過 Hard Gate 後才進 §4 的三指令工作流。

---

## 啟動自檢（每次互動開頭）

回答三問，答不出就退回**需求人帽子**寫卡片，不直接動程式:
1. **戴哪頂帽子?**（Y / X / 開發者 / Z）
2. **對應哪張 feature 卡?**（`features/F00X/`）
3. **哪份合約會被觸碰?**（glossary / acceptance / api-contracts）
