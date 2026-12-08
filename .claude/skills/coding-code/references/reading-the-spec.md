# Reading the Spec — 怎麼讀 `30_Implement/<session>/` 把規格翻成可執行的事

> 本檔是 **「怎麼讀」指南**，不是某個專案的規格。它只教你 **HOW TO READ** 一份 `/implement` 產出的 SPEC 來驅動執行——
> 不複製、也不假設任何專案的 layer 名、DoD id、sprint 內容。所有具體值都在執行當下**從 spec 讀**（晚綁定）。
>
> **最高原則：spec 與本指南衝突時，以 spec 為準（spec wins）。** 本指南描述格式與讀法；real values 永遠在 spec 裡。
> 凡是你想引用一個「具體的東西」，請用佔位符表示它的**來源**，不要寫死字面值：
> `〈layer-name from step2〉`、`〈DoD-id from step4〉`、`〈Story-id from step1〉`、`〈framework from step2_framework_survey〉`、
> `〈threshold from step4〉`、`〈sprint-N from step6〉`。

---

## 0. 五份必讀檔 + 一個原則

驅動執行只需要這個真相來源鏈（路徑全部相對於本次 session 目錄 `30_Implement/<session>/`）：

| 角色 | 檔案 | 你從它讀出什麼 |
|---|---|---|
| 鎖定 | `step0_implement_session.json` | session 名稱、`current_step`、`locked_decisions`、各 step 的計數欄位 |
| 入口 | `requirement_spec.md` | 追溯矩陣：story → layer → BC → SDLC → sprint → 知識卡 |
| 時間軸 | `step6_sprint_plan.md` | sprint 清單、每 sprint 的 Goal/Stories/BC、Critical Path、Story 依賴表 |
| 驗收 | `step4_sdlc_dod.md` | 每條 DoD 的 id + 量化門檻 + 來源 SDLC 階段 |
| 架構 | `step2_architecture_layers.md` + `step2_dependency_check.md` | 真實 layer 命名、各層可/禁 import、高風險 import 點 |

讀法的鐵則：**這份指南給格式，spec 給內容。** 你在任何一步「不知道要寫什麼/放哪層/什麼算完成」時，
不要從本指南或記憶補值——回查上表對應檔；**查不到就停下來問人**。

---

## 1. 定位 active session（先確定在做哪一個專案）

執行前必須先鎖定唯一一個 session。流程：

1. **掃描** `30_Implement/` 下的子目錄（忽略 `README.md`、`coding_pipeline.md`、`.gitkeep` 等非 session 檔）。
   每個 session 是一個目錄，名稱形如 `<YYYYMMDD>_<topic-slug>`。
2. **讀每個候選的** `step0_implement_session.json`，取 `session_id` / `source_hypothesis` / `pipeline_status` /
   `current_step` / `final_spec`。`pipeline_status` 顯示規劃半邊是否走完。
3. **依使用者語意匹配**：使用者講的 topic（或上一輪 `/implement` 剛產出的 session）對 `session_id` 或目錄 slug。
   若使用者沒講而**只有一個** session → 直接用它。
4. **歧義時不要猜**：若有多個 session 且無法由 topic 唯一對上 → **列出所有 session（目錄名 + `source_hypothesis` 一行摘要 + `pipeline_status`）並問使用者要做哪一個**。寧可問，不可賭錯專案。
5. **輸出根解析**：輸出寫到 `40_SourceCode/<session>/`，其中 `<session>` **鏡射** `30_Implement/<session>` 的目錄名（同名）。不要自創新名。

> Spec Hard Gate（在定位 session 之後、開始執行之前必過）：確認該 session 目錄下
> `requirement_spec.md` / `step2_architecture_layers.md` / `step4_sdlc_dod.md` / `step6_sprint_plan.md` 四檔都存在。
> 缺任一 → **拒絕執行**，並請使用者回 `/implement` 把規劃補完。

---

## 2. 讀 `step6_sprint_plan.md`（時間軸 + 依賴）

step6 是執行的時間軸。典型結構（標題可能因專案略有出入，以 spec 實際標題為準）：
`Story Sequencing 依賴圖` → `關鍵路徑（Critical Path）` → `Sprint Plan` 表 → `Iteration Cadence`。

### 2.1 抽 sprint 清單

找 `Sprint Plan` 那張表，逐列抽出每個 sprint：

| 你要抽的欄位 | 它是什麼 | 怎麼用 |
|---|---|---|
| Sprint 編號（`〈sprint-N from step6〉`）| `S1`/`S2`/… | 執行的時間索引 |
| 週次 | `W1-2` 之類 | 排程參考，不影響邏輯 |
| **Context / BC** | 該 sprint 主要落的 Bounded Context | 決定這段時間集中在哪個 context（減少 context 切換）|
| **Goal（demo-able）** | 一句「可展示的成果」 | 收口判準的白話版；注意它應是「跑得出來的東西」而非「繼續開發 X」|
| **Stories** | 該 sprint 要做的 `〈Story-id from step1〉` 清單（可能含 Scenario 號，如 `Sc1/Sc2`，或 Use Case 號）| 展開成下一層的 story 工作 |

把每個 sprint 正規化成一個三元組：**`{ story 清單, 每 story 的 DoD id, 帽子序列 }`**。

- **story 清單**：直接從該列 `Stories` 欄抽。
- **每 story 的 DoD id**：step6 不一定逐列標 DoD。要拿 DoD id，去 `requirement_spec.md` 追溯矩陣（§5）用 story id 反查它落在哪個 SDLC 階段 → 再到 `step4_sdlc_dod.md` 該階段下取對應 `〈DoD-id from step4〉`。**DoD id 與門檻一律從 step4 讀，不是從這裡或本指南。**
- **帽子序列**：由該 story 的工作性質推（需求文件 → 需求人 Y；抽象契約/分層 → 架構人 X；具體 impl+unit test → 開發者；CI/ops/metrics → 過程人 Z）。詳見 `references/hat-rules.md`。

### 2.2 抽 Critical Path 與 Story 依賴

- **關鍵路徑**：在 `關鍵路徑 / Critical Path` 段落，spec 會把硬依賴節點串成一條鏈（形如 `A → B → C → …`）並標節點數與跨幾個 sprint。把這條鏈當作**不可亂序**的骨幹：鏈上節點未綠，後面節點不准開工。spec 通常也會標「設計錯了全回頭的根」節點——那是最該先穩住的東西。
- **Story 依賴表**：找「Story X 需要 Y 先綠」這類前置表（可能在 `Story Sequencing` 段或獨立一張表）。讀法是「**開一個 sprint 前，先確認該 sprint 所有 story 的硬前置都已綠**」。前置未綠就排這個 sprint = 違反依賴，停下來。

### 2.3 sprint → 執行單

把 §2.1 + §2.2 合起來，一個 sprint 的執行單長這樣（值全部來自 spec）：

```
Sprint 〈sprint-N from step6〉
  Goal: 〈Goal from step6〉           # demo-able，收口時要真的 demo 得出來
  BC:   〈context from step6〉
  Stories:
    - 〈Story-id from step1〉
        前置（須已綠）: 〈deps from step6 依賴表〉
        DoD:           〈DoD-id from step4〉, …   # 從 step4 讀門檻
        帽子序列:       〈hat sequence〉            # 見 hat-rules.md
```

---

## 3. 讀 `step4_sdlc_dod.md`（驗收：把每條 DoD 翻成可跑的檢查）

step4 把 5 個 SDLC 階段（需求工程 / 系統設計 / 開發實作 / 系統測試 / 部署維運）各列出 Deliverables 與 **量化 DoD**。
每條 DoD 有三個你要抽的東西：

1. **id**（`〈DoD-id from step4〉`）—— 引用用的鍵。
2. **量化門檻**（`〈threshold from step4〉`）—— 例如「= 0」「≥ N%」「< ε」「≤ K pp」「> r」。**門檻數字一律從 step4 讀。**
3. **來源 SDLC 階段** —— 標出它屬於哪一階段，方便由追溯矩陣的 SDLC 欄反查。

### 3.1 DoD 種類 → 可執行檢查（GENERIC 對照）

DoD 的**種類**決定用哪個既有 gate 去驗。下表是**種類 → 跑法**的通用模式；**id 與門檻不在這裡，永遠來自 step4**。
工具一律用 spec 已規劃的既有 gate（import-linter / pytest / regen-check / git diff），**不重造輪子**。

| DoD 種類（由門檻語意判別）| 怎麼跑 | 通過判準（門檻來自 step4）|
|---|---|---|
| **dependency-rule DoD**（依賴法則 / 分層違規）| `import-linter`（讀 `.importlinter`，見 §4）| violations = 0；高風險 import 點全在 contract 內 |
| **coverage DoD**（覆蓋率）| `pytest --cov=<path-from-step2>`（path 取自 step2 該 layer/module 的真實路徑）| coverage ≥ `〈threshold from step4〉` |
| **numerical DoD**（數值對齊 / 誤差 / 餘弦）| `pytest` 斷言：比對 reference 值，控制在 tolerance 內 | 誤差 < / 相似度 > `〈threshold from step4〉` |
| **regen-drift DoD**（已 commit 的生成碼漂移）| `<regen-tool> --check`（看退出碼）| 退出碼 0（diff=0）；漂移 → ≠0 並列出檔案 |
| **shape DoD**（張量/資料形狀）| `pytest` shape 斷言 | 實際 shape 等於 spec 宣告的 `〈shape from step1/step4〉` |
| **smoke DoD**（端到端能跑起來）| 實際 run 該入口一次 | 退出碼 0（跑得起來、不崩）|

> 注意：有些 DoD 是**需求/設計階段的非數值門檻**（例如「每個 BDD scenario 都可量化」「依賴違規預測=0」「DDD 一致性裁決=consistent」）。
> 這類靠**人工核對 spec 檔本身**（核 step1/step2/step3 與追溯矩陣），不是跑 code。step4 會標清它的來源，照 step4 走。

### 3.2 BDD / coverage / 數值的歸口

- **BDD 通過率**：每個 story 的 acceptance scenario（`step1_user_stories.md` 的 BDD / `acceptance.feature`）→ `pytest` 跑該 feature，**demo 前要 100% 綠**。
- **per-context coverage**：覆蓋率 DoD 常以 **Bounded Context 為單位**分別量（每個 BC 一條獨立數字），任一未達 `〈threshold from step4〉` 即為未過——不要把多個 BC 平均成一個數字蒙混。
- **數值對齊**：reference 值（`.npy` / `.json` / golden file）由 spec 指定；對不齊（超過 tolerance）的項目要 **100% 標記並排除**，不可悄悄忽略。

### 3.3 健康度指標基線

step4 末通常有 3–5 項健康度指標（合格閾值 / 紅燈閾值）。`step5_devops_strategy.md` 會給完整版（測試金字塔分層、CI/CD、MTTR/SLA/DORA）。
讀法：把它當**持續性紅綠燈**，不是一次性閘——每個 sprint demo 前掃一遍（BDD 100%、per-BC coverage、regen-diff、測試金字塔四層各綠、高風險 import 點守門）。實際指標項與閾值從 step4/step5 讀。

---

## 4. 讀 `step2_architecture_layers.md` + `step2_dependency_check.md`（→ `.importlinter`）

這兩份決定 Onion 分層的**真實命名**與**依賴法則**，是 `.importlinter` 的來源。

### 4.1 從 `step2_architecture_layers.md` 抽

- **四層映射表**：抽每一層的**真實 module/package 命名**（`〈layer-name from step2〉`）。不要用通名「Domain/Application/…」當路徑——用 spec 寫的真實 import 路徑。
- **各層詳細**：每層的「可 import」「嚴禁 import」清單。這直接對應 import-linter 的 layered contract 與 forbidden contract。
- **衝突點（Conflict Points）**：spec 列的架構張力 + 各自的落層解法。執行時遇到這些點要照 spec 的解法走，不自創。

### 4.2 從 `step2_dependency_check.md` 抽

- **依賴法則檢查表**：哪些方向允許、哪些禁止（外層可依賴內層、內層不得反向）。
- **高風險 import 點**：spec 會點名數個最容易違規的 import 位置（session JSON 的 `step2_dependency_high_risk_points` 給數量）。**這些點 100% 要納入 `.importlinter` contract 管控**——它們是最先會破洞的地方。
- **Unplug Test**：拔掉資料源 / CLI / 框架後，內層（Domain）應 0 改動。把它當作分層是否真的乾淨的反向驗證。

### 4.3 寫成 `.importlinter`

把上面抽到的東西落成契約（值全部來自 step2）：

- **layered contract**：層序用 §4.1 的真實層名，由外到內排好，import-linter 自動禁止內層反向依賴。
- **forbidden contract**：把「嚴禁 import」清單與每個**高風險 import 點**寫成明確的 forbidden 規則。
- 收口時 `import-linter` 必須 **0 violations**；任一違規即 fail（對應 §3.1 的 dependency-rule DoD）。

> Frame 定型（Onion bootstrap）的完整步驟見 `references/onion-bootstrap.md`；本檔只負責「從 step2 讀出什麼」。

---

## 5. 讀 `requirement_spec.md` 追溯矩陣（六段對齊）

`requirement_spec.md` 的追溯矩陣（通常在「Traceability Matrix / 追溯矩陣」一節）是把所有東西串起來的索引。每一列是一條六段鏈：

```
〈Story-id from step1〉 → 落層〈layer-name from step2〉 → 〈Bounded Context from step3〉
        → 〈SDLC stage from step4〉 → 〈sprint-N from step6〉 → 〈Knowledge 卡〉
```

用途：

- **正查**：拿到一個 story，立刻知道它放哪層、屬哪個 BC、收口屬哪個 SDLC 階段（→ 取 DoD id）、排在哪個 sprint、錨哪張知識卡。
- **反查**：拿到一個 sprint（§2），用 sprint 欄反查它涵蓋哪些 story；拿到一條 DoD（§3），用 SDLC 階段欄反查它驗哪些 story。
- **完整性檢查**：spec 會標明哪些列**未滿六段**（例如某 fixture 尚缺知識卡，標 `[L1-missing]` 或「待補卡」）。這類缺口照 spec 的補卡路徑處理（通常回 `20_Knowledge/` 補卡後更新矩陣），不要自行補空。

矩陣是**索引**不是**真相來源本身**：每一段的細節仍回各自的 step 檔（layer→step2、BC→step3、DoD→step4、sprint→step6、story→step1）。

---

## 6. 收尾鐵則

1. **本指南給讀法，spec 給內容。** 任何具體 layer 名 / DoD id / 門檻 / sprint 內容，永遠現查 spec，不寫死、不憑記憶。
2. **spec wins。** 本指南與 spec 衝突 → 以 spec 為準。
3. **查不到就停。** 真相來源鏈裡找不到答案 → 不自行發明，停下來問人。
4. **既有 gate 優先。** 收口一律用 import-linter / pytest / regen-check / git diff，不重造工具。
