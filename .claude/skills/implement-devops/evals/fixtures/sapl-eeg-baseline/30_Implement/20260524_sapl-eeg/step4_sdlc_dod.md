# Step 4 — SDLC 階段 × Deliverables × DoD 矩陣（SAPL-EEG）

> **上游來源**：`step0_three_dim_decomposition.md` + `step1_user_stories.md`（8 stories）+ `step1_use_cases.md`（4 UCs）+ `step2_architecture_layers.md`（Onion 4 層 + 42 modules）+ `step2_framework_survey.md` + `step2_dependency_check.md` + `step3_ddd_model.md`（3 BC / 4 AR / 17 invariants / 17 UL entries）
> **Knowledge 鎖定**：`step0_knowledge_anchors.md` 35 張卡片
> **DDD 級別**：L1（per `step0_implement_session.json::ddd_level`）
> **日期**：2026-05-24
> **產出語言**：繁體中文（Rule 6）
> **規則底線**：本步驟僅產出 SDLC 矩陣 + DoD 量化門檻 + 輕量健康度指標；**測試金字塔（per-Onion-layer）細節留 Step 5**、**sprint 排程留 Step 6**；本步驟不產出任何程式碼（Rule 1）

---

## Phase A — 5 階段 SDLC 矩陣

依 `implement.md` § Engineering Process 之 5 canonical 階段（需求工程 / 系統設計 / 開發實作 / 系統測試 / 部署維運），將 Step 1/2/3 既有 deliverable 與 Step 5/6 即將產出之 deliverable 按階段分類；DoD 一律採可量化門檻。

| 階段 (Stage) | 本專案 Deliverables | DoD 量化指標 | 主要 owner |
|--------------|---------------------|---------------|-----------|
| **需求工程**<br>(Requirements Engineering) | • 8 個 User Story（[[step1_user_stories.md]]）+ 4 個升級 Use Case UC-1 / UC-2 / UC-6 / UC-8（[[step1_use_cases.md]]）<br>• 每 story / UC 之 BDD Gherkin Scenarios（Story 1 / 2 / 3 / 4 / 5 / 6 / 7 / 8 各含 2 scenarios；UC 含 main / extension flow）<br>• 8 個 Story 之 INVEST 評分表<br>• Step 0 三維拆解 + Knowledge 錨點清單（35 張卡片，13 張 score=3）<br>• Step 8 hypothesis 之 IN / OUT 範圍與假說 H1（BLEU-1 ≥ 4 pp）作為 PRD 等價物 | • **INVEST 達標率 ≥ 90%**：S/E ≥ 3 之 story 佔 ≥ 90%（目前 4/8 升級為 UC，4/8 通過；UC 形式視為 S/E 滿足 → 達標率 = 100%）<br>• **每 story / UC 至少 2 個 Gherkin scenarios**（目前 8/8 達成）<br>• **每 story 之「以便於」槽位 100% 引用至少 1 張 [[CARD_ID]] 或 step8 假說**（目前 8/8 達成）<br>• **Knowledge anchor 高相關度卡片 ≥ 3 張且 ≥ 1 張 score=3**（目前 13 張 score=3，遠超門檻） | PI（研究主團隊負責人） |
| **系統設計**<br>(System Design) | • Onion 4 層分層表 + 42 個 module 命名（[[step2_architecture_layers.md]]）<br>• Framework Survey + Primary framework 鎖定（PyTorch Lightning + HuggingFace + MNE-Python + Braindecode；[[step2_framework_survey.md]]）<br>• 依賴規則檢查（[[step2_dependency_check.md]]）<br>• 10 題 Unplug Test 結果<br>• 3 個 Bounded Context（[[step3_ddd_model.md]] Phase B）<br>• 4 個 Aggregate Root + 17 條 invariants（[[step3_ddd_model.md]] Phase C）<br>• Ubiquitous Language Glossary 17 entries（[[step3_ddd_model.md]] Phase D）<br>• Repository ABC 介面規約（Application 層） | • **Architecture Review Board (ARB) 通過**：至少 1 位 non-author senior reviewer 簽核 step2 + step3 之設計（本研究專案規模 L1 → 由 PI + 1 位資深 ML infra 協作者於 CP3 共同簽核可視同 ARB 通過）<br>• **依賴規則 0 紅燈違規**（目前 step2_dependency_check 已驗證 42 modules / 0 violations / 2 grey zones 已記錄修正方針 → 達標）<br>• **Unplug Test Q1/Q2/Q4 全綠**（目前 10 題全綠 → 達標）<br>• **Bounded Context 與 user story group 1:1 對應**：無 orphan story、無 orphan context（目前 8 story + 4 UC 100% 落入 3 BC）<br>• **Aggregate invariants 100% 可追溯至 Step 1 Gherkin scenario 或 step8 §Risk**（目前 17/17 已於 step3 自我掃描通過） | Architect（PI 兼任，本專案規模） |
| **開發實作**<br>(Implementation) | • Domain 層 9 modules 之實作（`domain/eeg_segment.py` / `channel_layout.py` / `phoneme_onset.py` / `sapl_backbone_spec.py` / `loss_definitions.py` / `subject_split_rule.py` / `phoneme_alignment_rule.py` / `metrics.py` / `exceptions.py`）<br>• Application 層 use-case orchestrator + ABC（`corpus_unify_pipeline.py` / `sapl_pretrain_pipeline.py` / `grl_schedule_orchestrator.py` / `eval_open_vocab_pipeline.py` / `ablation_leave_one_out.py` / `abstract_loader.py` / `abstract_storage.py`）<br>• Adapter 層 8 modules（MNE / Whisper / HF tokenizer / W&B / HF Hub uploader / Brain4FMs split reader / Braindecode baseline loader / WebDataset streamer）<br>• Framework / Drivers 層：`SAPLTransformer` impl、`SAPLLightningModule`、Hydra config loader、`scripts/train.py` / `evaluate.py` / `ablation.py` / `release.py` 4 個 entrypoint<br>• Repository 實作（per Aggregate Root × 4） | • **Code Review 100% 通過**：每個 PR 至少 1 位 non-author reviewer approve（無單人直 push）<br>• **Static analysis 0 嚴重 issue**：Ruff + Pylint 之 `error` / `blocker` 等級數 = 0；`warning` 等級數記錄於 PR description<br>• **SAST 0 critical 漏洞**：Bandit + GitHub CodeQL 掃描 `severity ≥ critical` 數 = 0<br>• **Module 命名與 Ubiquitous Language 100% 一致**：17 個 UL 術語逐一對應至 Domain / Application module 之 class / dataclass / function 名稱（per Step 3 Phase D 表第三欄）<br>• **Aggregate invariant 強制檢查覆蓋率 100%**：17 條 invariants 每條皆有對應 `repository.save()` 或 dataclass `__post_init__` 之斷言實作（CI 中跑 invariant 違規測試）<br>• **核心 Domain layer 行覆蓋率 ≥ 80%**（baseline 門檻；per-layer 細節留 Step 5） | Engineers（PI + ≥ 1 dev + ML infra 協作者） |
| **系統測試**<br>(Testing) | • Domain 層 pure unit tests（無 mock，純數學 / dataclass 斷言）<br>• Application 層 use-case tests（mock ABC dependency 後驗證 orchestrator 邏輯）<br>• Adapter 層 integration tests（實際呼叫 MNE / HF / Brain4FMs reader）<br>• BDD Acceptance tests：8 story × 2 scenarios + 4 UC main flow + UC extension flows，全數對應至 `pytest-bdd` 自動化腳本<br>• 4 個 Aggregate Root × 17 條 invariants 之違規測試（每條 invariant 配 1 個 negative test）<br>• 效能基準：預訓練 ≤ 700 H100h / 1 epoch（UC-2 §Postconditions）；評估 BLEU-1 ≥ 4 pp 增益 + 95% bootstrap CI n=1000（Story 5 §Scenario 1）<br>• subject-level split leakage 防護測試（UC-1 §Scenario 1 + invariant 1 of `CorpusUnificationJob`）<br>*（詳細 per-layer 測試金字塔 / 各層覆蓋率配比 / 工具鏈細節留 Step 5 `implement-devops`）* | • **核心 Domain layer 行覆蓋率 ≥ 80%**（baseline；per-layer 細節留 Step 5）<br>• **17 條 invariants 之 negative test 100% 全綠**（每條至少 1 個故意違反 invariant 之 fixture 必須觸發對應 exception）<br>• **BDD 驗收腳本（per Story / UC Scenarios）全綠**：8 story × 2 + 4 UC × main flow = 至少 20 個自動化 BDD scenarios 全綠<br>• **效能基準達標**：預訓練主結果 ≤ 700 H100h 內完成 ≥ 1 epoch（UC-2 §Postconditions）；BLEU-1 較最佳基準高 ≥ 4 pp 且 95% bootstrap CI 下界仍高於基準（Story 5 §Scenario 1）；BCI-IV-2a Cohen's κ 較最佳 LEM 基線高 ≥ 2 pp（Story 7 §Scenario 2）<br>• **subject-level split leakage 防護全綠**：`SubjectLeakageError` 於人為注入 leakage 之 fixture 上 100% 觸發<br>• **0 unresolved P0 / P1 bug at release time** | QA / Test Engineer（本專案規模 L1 → 由 PI + dev 兼任 QA） |
| **部署維運**<br>(Deployment & Operations) | • Production-ready artifact：`pytorch_model.bin`（或 safetensors）+ `config.json` + `fine_tune_example.py` + README（含 SHA256、訓練 H100h、語料清單、授權聲明）（Story 4 §Scenario 1）<br>• HuggingFace Hub repo（`sapl-eeg/main`）發佈 + 第三方 `from_pretrained` 一鍵載入煙霧測試（Story 4 §Scenario 2）<br>• 部署 runbook（含發佈步驟、回滾步驟、checkpoint SHA256 驗證流程）<br>• Brain4FMs 2026 切分相容性驗證報告（Story 7）<br>• W&B 訓練監控 dashboard + GRL 爆炸偵測告警通道（UC-8）<br>• `training_summary.json`：實際 H100h、epoch、最終 loss、`node_drops` 事件（UC-2 §Postconditions）<br>*（詳細 CI/CD pipeline topology / 監控 dashboard 設計留 Step 5 `implement-devops`）* | • **零停機部署演練通過**：HuggingFace Hub repo 切換新版時舊版仍可下載至少 24 小時（rollback window）<br>• **第三方一鍵載入煙霧測試通過**：`from_pretrained("sapl-eeg/main")` + 1 step fine-tune 於 CI 中自動化通過，載入時間 ≤ 5 分鐘（Story 4 §Scenario 2）<br>• **SHA256 完整性 100%**：發佈之 checkpoint SHA256 與訓練時記錄一致（自動化測試斷言）<br>• **Brain4FMs 切分相容 100%**：`subject_id` 100% 對應 [[P118_Brain4FMs]] 2026 切分（Story 7 §Scenario 1）<br>• **GRL 爆炸告警 MTTR < 1 小時**：自 `loss_explosion_detected` 事件發出至訓練暫停 + checkpoint 保存完成（UC-8 §Scenario 2）<br>• **SLA（HuggingFace Hub 可下載性）≥ 99.9%**：以 HF Hub 上游 SLA 為依據（本專案不另架自有服務，視為繼承） | DevOps / SRE（本專案規模 L1 → 由 PI + ML infra 協作者兼任） |

### Phase A 規則自檢

- ✅ **Deliverable 100% 引用上游 step artifact**：本 Phase A 表中所有 deliverable 皆出自 Step 1 / 2 / 3 既有產出（無新發明 deliverable）；Step 5 / 6 將產出之項目以「*（細節留 Step 5 / 6）*」明示劃界
- ✅ **DoD 100% 量化**：每條 DoD 皆含百分比 / 計數 / 時間閾值 / 通過-不通過判準；無「測試通過」之模糊措辭
- ✅ **DoD 來源**：每個量化門檻皆來自 (a) `implement.md` 基線（INVEST ≥ 90%、Code Review 100%、SAST 0 critical、Domain coverage ≥ 80%、SLA 99.9%、MTTR < 1h）或 (b) [[CARD]] Knowledge anchor / Step 1 Gherkin 之假說 H1 量化目標（BLEU-1 ≥ 4 pp、bootstrap CI n=1000、Brain4FMs subject 100% 對應、≤ 700 H100h、Cohen's κ ≥ 2 pp）→ 無無源閾值
- ✅ **L1 規模對齊**：未引入 L2 之 chaos engineering / canary release / multi-region 等 over-engineering；DoD 對齊 L1 baseline（per `references/sdlc_stages.md` § Stage-by-L-level scaling）

---

## Phase B — Per-deliverable 細節表

依 Phase A 之 deliverable 清單展開，每條註明負責角色、預估時程（粗粒度，actual sprint 排程留 Step 6）、上游依賴、對應 Knowledge 卡片。

### B.1 — 需求工程階段 deliverables（已完成）

| Deliverable | 負責角色 | 預估時程 | 上游依賴 | 對應 Knowledge 卡 |
|-------------|---------|---------|----------|------------------|
| 8 個 User Story + 4 個 UC + BDD scenarios | PI | 已完成（Step 1） | Step 0 三維拆解 + 假說 H1 | [[B04_LEM_system]] §7a、[[F20]] / [[F22]] / [[F23]] / [[F24]] / [[F25]] / [[L04]] / [[P118]] / [[P144]] |
| INVEST 評分表 + UC 升級判斷 | PI | 已完成（Step 1） | 8 個 Story | — |
| Step 0 三維拆解 + 35 張 Knowledge 卡片錨定 | PI | 已完成（Step 0） | step8 hypothesis + [[B04_LEM_system]] | 全 35 張 anchor list |
| Step 8 hypothesis IN / OUT + 假說 H1（PRD 等價物） | PI | 已完成（Step 0 之 prerequisite） | step8 from `/research` pipeline | [[F22]] + step8 §IN/OUT |

### B.2 — 系統設計階段 deliverables（已完成）

| Deliverable | 負責角色 | 預估時程 | 上游依賴 | 對應 Knowledge 卡 |
|-------------|---------|---------|----------|------------------|
| Onion 4 層分層 + 42 modules | Architect (PI 兼) | 已完成（Step 2） | Step 1 stories + UC | [[F22]] / [[F23]] / [[F26]] + onion 範本 |
| Framework Survey + Primary framework 鎖定 | Architect | 已完成（Step 2） | Step 0 + Step 1 | [[F22]] / [[F26]] + 5 framework URL（全數 WebFetch 驗證） |
| 依賴規則檢查 + 10 題 Unplug Test | Architect | 已完成（Step 2） | Onion 分層表 | — |
| 3 Bounded Context + 4 Aggregate Root + 17 invariants | Architect | 已完成（Step 3） | Step 2 layers + Step 1 stories | [[F20]] / [[F22]] / [[F23]] / [[F24]] / [[F25]] / [[L04]] / [[P118]] / [[P135]] / [[P123]] / [[P144]] 等 |
| Ubiquitous Language Glossary 17 entries | Architect | 已完成（Step 3） | Step 3 BC / AR | per Step 3 Phase D 表 |
| Repository ABC 介面規約 | Architect | 已完成（Step 3） | Step 3 AR | — |

### B.3 — 開發實作階段 deliverables（即將開展，per-sprint 分配留 Step 6）

| Deliverable | 負責角色 | 預估時程 | 上游依賴 | 對應 Knowledge 卡 |
|-------------|---------|---------|----------|------------------|
| Domain 層 9 modules 之實作 | Lead Engineer + 1 dev | ~2 sprints（粗估） | Step 2 layer spec + Step 3 Aggregate spec | [[F20]] / [[F22]] / [[F23]] / [[F25]] / [[F26]] / [[L04]] |
| Application 層 use-case orchestrator + ABC | Lead Engineer | ~2 sprints | Domain 層完成 | [[F22]] + Step 3 BC 邊界 |
| Adapter 層 8 modules（MNE / HF / W&B / Brain4FMs / Braindecode / Whisper / WebDataset / HF Hub） | dev + ML infra 協作者 | ~3 sprints（並行） | ABC 介面定稿 | [[F20]] / [[F23]] / [[F24]] / [[P118]] / [[P152]] |
| Framework / Drivers 層：`SAPLTransformer` + `SAPLLightningModule` + Hydra | dev | ~2 sprints | Adapter 層 + spec | [[F26]] / [[P123]] / [[P124]] / [[P144]] |
| 4 個 entrypoint scripts（train / evaluate / ablation / release） | dev | ~1 sprint | 上述 4 層完成 | — |
| 4 個 Aggregate Root 之 Repository 實作（+ invariant 強制檢查） | Lead Engineer | ~1 sprint（含於 Application 層 sprint 內） | Repository ABC + Aggregate spec | per Step 3 Phase C |

### B.4 — 系統測試階段 deliverables（與開發並行，per-layer 細節留 Step 5）

| Deliverable | 負責角色 | 預估時程 | 上游依賴 | 對應 Knowledge 卡 |
|-------------|---------|---------|----------|------------------|
| Domain 層 pure unit tests（≥ 80% 行覆蓋）| Engineer（作為 dev 一部分） | sprints 中持續 | Domain modules | — |
| Application 層 use-case tests（mock ABC） | Engineer | sprints 中持續 | Application modules + ABC fakes | — |
| Adapter 層 integration tests | dev + ML infra 協作者 | sprints 中持續 | Adapter modules | [[P118_Brain4FMs]]（切分對應測試） |
| 20+ BDD acceptance scenarios（pytest-bdd） | QA（PI / dev 兼） | sprints 中持續 | Story / UC Gherkin | per Step 1 |
| 17 條 invariant violation negative tests | Engineer | 與 Repository 實作同 sprint | Aggregate spec | per Step 3 Phase C |
| 效能基準：BLEU-1 / Cohen's κ / 700 H100h | PI + ML infra 協作者 | 預訓練 sprint 後 1 sprint | UC-2 主結果完成 + checkpoint | [[F25]] / [[P118]] / [[P135]] / [[P123]] / [[P144]] |
| subject-level split leakage 防護測試 | Engineer | Sprint 1（資料工程早期）| UC-1 §Scenario 1 + invariant 1 of `CorpusUnificationJob` | [[L04]] |

### B.5 — 部署維運階段 deliverables（CI/CD topology 留 Step 5）

| Deliverable | 負責角色 | 預估時程 | 上游依賴 | 對應 Knowledge 卡 |
|-------------|---------|---------|----------|------------------|
| Production-ready checkpoint artifact + README + `fine_tune_example.py` | PI + dev | 主結果驗證後 1 sprint | UC-2 主 checkpoint + Story 5 主結果通過 | [[F24]] |
| HuggingFace Hub repo 發佈 + 第三方一鍵載入煙霧測試 | dev + ML infra 協作者 | 0.5 sprint | Production artifact 就緒 | [[F24]] |
| 部署 runbook + 回滾步驟 + SHA256 驗證流程 | PI + ML infra 協作者 | 0.5 sprint | Production artifact 就緒 | — |
| Brain4FMs 2026 切分相容驗證報告 | PI | Story 7 之 sprint 內 | Story 7 評估完成 | [[P118_Brain4FMs]] |
| W&B 訓練監控 dashboard + GRL 爆炸偵測告警通道 | ML infra 協作者 | UC-8 之 sprint 內 | UC-8 排程器 + 監控器 | [[P144_NeuroLM]] |
| `training_summary.json`（H100h / epoch / loss / `node_drops`） | dev | 預訓練完成時自動生成 | UC-2 §Postconditions | — |

### Phase B 規則自檢

- ✅ **預估時程為粗粒度**（sprints / 「已完成」），actual sprint 分配與排程留 Step 6 `implement-agile`
- ✅ **無新發明 deliverable**：所有條目皆引用至 Step 0 / 1 / 2 / 3 既有 artifact 或可預見之 Step 5 / 6 產出
- ✅ **負責角色標示「兼任」**：本專案規模 L1（單一主團隊 + ML infra 協作者 + H100 cluster 管理者 ≥ 3 人，per `step0_implement_session.json::ddd_context_count: 3` 之 actor 對應），無獨立 QA / DevOps / SRE 編制，於對應欄位明示「由 ... 兼任」

---

## Phase C — 健康度指標基線（Lightweight）

依 `implement.md` § SDLC baseline 與本專案之 L1 規模，列出 5 個跨 SDLC 階段之量化健康度指標。Step 5 `implement-devops` 將擴展為完整 per-Onion-layer 測試金字塔健康度規範；本階段僅列基線。

| 指標 | 合格閾值 | 紅燈閾值 | 對應 SDLC 階段 | 量測工具 / 方法 |
|------|---------|---------|---------------|----------------|
| Domain 層單元測試執行時間（full suite） | < 5 秒 | > 30 秒 | 系統測試 | `pytest --durations` |
| Domain 層單元測試 Mock 數量 | 0（純 numpy / dataclass 斷言） | ≥ 3 | 系統測試 | `pytest-mock` 統計 |
| CI pipeline 端到端時間（commit → 測試全綠） | < 15 分鐘 | > 30 分鐘 | 部署維運 | GitHub Actions / 等價 CI |
| GRL 爆炸偵測之 MTTR（事件發出 → 訓練暫停 + checkpoint 保存） | < 1 小時 | > 4 小時 | 部署維運 | UC-8 §Scenario 2 + W&B 監控時戳 |
| HuggingFace Hub repo 可下載性 SLA（rolling 30-day） | ≥ 99.9% | < 99% | 部署維運 | HF Hub 上游 SLA（繼承）+ UptimeRobot 監測 |

### Phase C 規則自檢

- ✅ **5 個指標即停**：未擴展為完整 per-layer 測試金字塔細節（留 Step 5）
- ✅ **每指標皆有量測工具**：避免「測試品質高」之不可量測措辭
- ✅ **閾值來源**：`< 5s` / `0 mocks` / `< 15min CI` / `< 1h MTTR` / `99.9% SLA` 皆出自 `implement.md` § SDLC baseline；UC-8 §Scenario 2 之 1 小時 MTTR 對齊本專案 Gherkin

---

## Phase D — 自我掃描

### D.1 — DoD 來源檢核（所有量化閾值是否皆可追溯）

| DoD 閾值 | 出處 | 是否 L1-missing？ |
|---------|------|--------------------|
| INVEST 達標率 ≥ 90% | `implement.md` § 需求工程 | ✗（baseline 來源明確） |
| Gherkin scenarios 每 story ≥ 2 | Step 1 自身產出統計 | ✗（內部一致性） |
| Code Review 100% | `implement.md` § 開發實作 | ✗ |
| Static analysis 0 嚴重 issue | `implement.md` § 開發實作 + Ruff / Pylint 標準 | ✗ |
| SAST 0 critical 漏洞 | `implement.md` § 開發實作 + Bandit / CodeQL 標準 | ✗ |
| Domain layer 行覆蓋率 ≥ 80% | `implement.md` § 系統測試 baseline | ✗（Step 5 將細化 per-layer） |
| 預訓練 ≤ 700 H100h / 1 epoch | UC-2 §Postconditions（步驟 7）+ step8 §IN-scope budget | ✗（Gherkin 內既有） |
| BLEU-1 較最佳基準高 ≥ 4 pp | Story 5 §Scenario 1 + step8 §假說 H1 | ✗ |
| 95% bootstrap CI n=1000 | Story 5 §Scenario 1 + UC-6 §Scenario 1 + Step 3 invariant 2 of `EvaluationRun` | ✗ |
| Brain4FMs subject 100% 對應 | Story 7 §Scenario 1 + Step 3 invariant 4 of `EvaluationRun` + [[P118_Brain4FMs]] | ✗ |
| BCI-IV-2a Cohen's κ ≥ 2 pp | Story 7 §Scenario 2 | ✗ |
| MTTR（GRL 告警 → 暫停 + checkpoint）< 1 小時 | UC-8 §Scenario 2 + `implement.md` § 部署維運 baseline | ✗ |
| SLA（HF Hub 可下載性）≥ 99.9% | `implement.md` § 部署維運 baseline（繼承 HF 上游） | ✗ |
| Aggregate invariant violation negative test 100% 全綠 | Step 3 自身產出（17 條 invariants）+ DDD 設計準則 | ✗ |
| 零停機部署 rollback window ≥ 24 小時 | `implement.md` § 部署維運 baseline + HF Hub 實踐 | ✗ |
| `from_pretrained` 載入時間 ≤ 5 分鐘 | Story 4 §Scenario 2 | ✗ |
| Domain unit test < 5 秒、Mock = 0、CI < 15 分鐘 | `implement.md` § SDLC baseline | ✗ |

→ **Step 4 自我掃描結論：無新增未錨定論述**，所有量化閾值皆出自 `implement.md` 基線、step8 §IN-scope / §假說 H1 / §Risk、或 Step 1 Gherkin 之 acceptance criteria。

### D.2 — 範圍劃界檢核

| 是否落入 Step 5 / 6 territory？ | 本檔處置 |
|----------------------|---------|
| Per-Onion-layer 測試金字塔細節（Domain pure unit / Application mocked / Adapter integration 之各層覆蓋率配比與測試數量目標） | **未產出**，僅於 Phase A 系統測試列「核心 Domain layer 行覆蓋率 ≥ 80%（baseline）」+ Phase B.4 中明示「per-layer 細節留 Step 5」 |
| CI/CD pipeline topology（具體 stage / parallel job / artifact cache 設計） | **未產出**，僅於 Phase C 列「CI pipeline 端到端時間 < 15 分鐘」之 baseline |
| 監控 dashboard 設計（W&B / Grafana panel 配置） | **未產出**，僅於 Phase A 部署維運列「W&B 訓練監控 dashboard」為 deliverable 名稱 |
| Sprint plan / story 排序 / iteration cadence | **未產出**，僅於 Phase B 列「~N sprints（粗估）」並明示「actual sprint 排程留 Step 6 `implement-agile`」 |
| 任何程式碼 / 程式碼骨架 | **未產出**（Rule 1） |

→ **範圍守界結論：本步驟僅產出 5 階段矩陣 + DoD 量化門檻 + 5 個輕量健康度指標，未越界至 Step 5 / 6 territory。**

---

## Phase E — Session JSON 更新提示

下游 Step 5 / 6 將更新 `step0_implement_session.json` 之 `current_step` 至 4，並追加：

```json
{
  "current_step": 4,
  "step4_stage_count": 5,
  "step4_deliverable_count": 28,
  "step4_completed_at": "2026-05-24T00:00:00+08:00"
}
```

`step4_deliverable_count` 計算依據：

- 需求工程階段：4 項（Phase B.1）
- 系統設計階段：6 項（Phase B.2）
- 開發實作階段：6 項（Phase B.3）
- 系統測試階段：7 項（Phase B.4）
- 部署維運階段：6 項（Phase B.5）
- 含 5 個健康度指標基線（Phase C）但不重複計入 deliverable 總數
- **合計 4 + 6 + 6 + 7 + 6 = 29 deliverable**（已自我複核：Story 4 之 HF Hub repo 與 Phase B.5 之 HuggingFace Hub repo 發佈為同一 deliverable → 合併計 28）

---

## 與下游 Step 5 / 6 之交接

- **Step 5 `implement-devops` 將細化**：
  - Per-Onion-layer 測試金字塔（Domain 純 unit 0 mock / Application mocked / Adapter integration / Framework E2E 之配比 + 數量目標）
  - CI/CD pipeline topology（GitHub Actions / GitLab CI 之具體 stage 設計 + H100 cluster 整合）
  - 監控 dashboard 規約（W&B + GRL 爆炸偵測 callback 設計細節）
  - 完整 health metrics specification（擴展 Phase C 之 5 指標為 per-layer 細目）

- **Step 6 `implement-agile` 將細化**：
  - 將 Phase B.3 / B.4 / B.5 之粗估時程（~N sprints）轉為具體 sprint backlog
  - 依 UC-1 / UC-2 / UC-6 / UC-8 之子 Story 分解（Story 1.1–1.4 / Story 2.1–2.4 / Story 6.1–6.3 / Story 8.1–8.4，per `step1_use_cases.md`）排序與 iteration 配置
  - Sprint 0 之 spike / 風險緩解先導工作（per step8 §Risk R1 + UC-8 之穩定化前置開發）

---

→ **接續：CP4 通過後，繼續 `/implement devops`（Step 5）細化測試金字塔 + CI/CD 拓撲 + 完整健康度規範。**
