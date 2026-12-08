# Unsupported Claims Log — SAPL-EEG

> CP gate（檢查點關卡）會在每個 checkpoint 顯示此清單，請使用者三選一處置：**補卡 / 降級 L2 並寫推導 / 砍掉**。
>
> 此檔由 Step 0 建立並由 Step 1/2/3/4/5/6 沿用追加。請勿刪除既有列，僅追加新發現。

| Step | Section | Claim (excerpt) | Severity | Disposition |
|------|---------|-----------------|----------|-------------|

目前無未錨定論述。

---

## 自我掃描備註（Step 0 — 2026-05-24）

`step0_three_dim_decomposition.md` 三段域論述皆已成功錨定至 `step0_knowledge_anchors.md` 收錄之卡片：

- 「功能需求維度」：使用者描述錨定至 [[B04_LEM_system]] §7a；痛點錨定至 [[L04_LEM_Eval_Pretraining_Feedback_Failure]] + [[F22_LEM_Pretraining_Objective]]；交付價值（部署檢查點 / 消融證據）錨定至 [[F24_LEM_Post_Pretraining_Deployment]] + [[F25_LEM_Evaluation_Benchmarking]] + [[P118_Brain4FMs]]
- 「系統架構維度」：核心邏輯模組逐一錨定至 [[F20]] / [[F22]] / [[F23]] / Plane Tokenization Points（[[P124]] / [[P116]]）；對抗損失設計錨定至 [[P144_NeuroLM]]；對照保守設計錨定至 [[F26_LEM_Backbone_Architecture]] / [[P164_FOOOF]]
- 「工程過程維度」：時間框架直接源自 step8 §IN-scope timeframe（hypothesis 內既有，視為 L1 anchor 對等）；風險 R1–R4 皆錨定至 [[P144_NeuroLM]] / [[F20_LEM_Pretraining_Data_Engineering]] / [[P135_LaBraM]] / [[P123_CBraMod]] 或 step8 §Risk Assessment

2D Seeds 三段皆以 L2 anchoring 格式書寫，明確列出 `(derived from ...)` 譜系。

**結論**：本次 Step 0 未產生 L1-missing 論述。下游 Step 1/2/3 若引入新領域聲明（如具體 Aggregate Root 命名、DoD 量化門檻）須再自我掃描並追加。

---

## 自我掃描備註（Step 1 — 2026-05-24）

`step1_user_stories.md` 共 8 個 User Story，皆通過 L1 錨定檢核：

- **「身為」槽位**（目標使用者）：Story 1–6、8 皆引用 [[B04_LEM_system]] §7a；Story 7 引用 [[F25_LEM_Evaluation_Benchmarking]] + [[P118_Brain4FMs]]。無 fabricated 「身為使用者」之 generic persona。
- **「以便於」槽位**（價值聲明）：8 個 Story 之價值皆錨定至 [[F20]] / [[F22]] / [[F23]] / [[F24]] / [[F25]] / [[L04]] / [[P118]] / [[P144]] 並對應假說 H1（BLEU-1 ≥ 4 pp）或 step8 §Risk 之具體量化目標。無 generic「提升效率」之聲明。
- **INVEST 評分依據**：均採 L2 anchoring 格式（`derived from [[A]] + [[B]]`），符合「判斷可推導」之 Rule 2 規範。
- **Gherkin Then 子句**：每條 Then 皆含可測試之具體斷言（數值門檻、狀態名、output 欄位、log 事件），無「正常運作」之模糊措辭。

`step1_use_cases.md` 共 4 個升級 Use Case（UC-1 / UC-2 / UC-6 / UC-8），其 Primary Actor、Scope、Postconditions 皆延續上游 Story 之 [[CARD]] 錨定，未引入新領域聲明。

**Step 1 掃描：無新增未錨定論述。**

---

## 自我掃描備註（Step 2 — 2026-05-24）

`step2_framework_survey.md` + `step2_architecture_layers.md` + `step2_dependency_check.md` 共三檔，所有領域命名與設計選擇皆通過 L1 / L2 錨定（詳見 step2_dependency_check.md §D3 表）：

- **框架選擇之合理性**：primary = PyTorch Lightning,搭配 HuggingFace transformers + MNE-Python + Braindecode；5 個候選 URL 全數通過 WebFetch reality check，4 個 12-月活躍（Lightning-Hydra-template 為範本參考非執行期依賴）
- **Module 命名之 L1 錨定**：Domain 層 9 個 module 命名（`EEGSegment` / `ChannelLayout` / `PhonemeOnset` / `SAPLBackboneSpec` / 三損失公式 / `subject_split_rule` / `phoneme_alignment_rule` / `metrics`）逐一對應至 [[F20]] / [[F22]] / [[F23]] / [[F25]] / [[F26]] / [[L04]] / [[P114]] / [[P116]] / [[P118]] / [[P123]] / [[P124]] / [[P137]] / [[P144]] 等 14 張卡片
- **5 個衝突點之解決**：皆採洋蔥架構標準 pattern（spec ↔ impl 拆分、Adapter 包裝 fat-entity、ABC 隔離框架），錨定至 `references/onion_architecture_layers.md` 與 `references/framework_mapping_examples.md` 之 HuggingFace+PyTorch / MNE-Python 範例
- **10 題 Unplug Test**：全數通過（無 "需要改寫" 答案），證明本設計之框架依賴未反向洩漏至 Domain / Application
- **依賴規則檢查**：42 個 module 0 違規，2 處邊界灰區皆已記錄修正方針

**Step 2 掃描：無新增未錨定論述。**

---

## 自我掃描備註（Step 3 — 2026-05-24）

`step3_ddd_model.md` 共 3 個 Bounded Context、4 個 Aggregate Root、17 條 invariants、17 個 Ubiquitous Language entries、5 個 L1→L2 evolution triggers，所有命名與設計選擇皆通過 L1 錨定：

- **演化級別推薦（L1）之合理性**：12 個可排程單元（8 stories + 4 UCs）落於 L1 區間（6–15）；T1.4（≥ 3 角色 actor）、T1.5（12 個月壽命）、T1.3（subject-leakage invariant）三項 L0→L1 trigger 已觸發；L1→L2 之 T2.1–T2.5 五項皆未觸發，故 L2 暫不需要
- **3 個 Bounded Context 之 L1 錨定**：
  - Context 1 (Pretraining Data Engineering) → [[F20]] + [[F23]] + [[L04]] + [[P124]] / [[P116]] + [[P152]]
  - Context 2 (Foundation Model Training) → [[F22]] + [[F26]] + [[P123]] + [[P135]] + [[P144]] + [[P137]] + [[P114]] + [[P126]]
  - Context 3 (Evaluation & Deployment) → [[F24]] + [[F25]] + [[P118]] + [[P135]] + [[P123]] + [[P144]]
- **4 個 Aggregate Root 之 L1 錨定**：
  - `CorpusUnificationJob` → [[F20]] + [[L04]] + [[P152]]
  - `PretrainingRun` → [[F22]] + [[F26]] + [[P144]] + [[P123]] + [[L04]]
  - `AblationStudy` → [[F22]] + [[L04]]
  - `EvaluationRun` → [[F25]] + [[F24]] + [[P118]] + [[P135]] + [[P123]] + [[P144]]
- **17 條 invariants 之來源可追溯**：每條 invariant 皆對應至 Step 1 之 Gherkin Scenario（如 subject-level split 防洩漏 ← UC-1 §Scenario 1 + EF-3、checkpoint 寫入時機 ← UC-2 §EF-1 + UC-8 §Scenario 2、bootstrap CI n=1000 ← Story 5 §Scenario 1 + UC-6 §Scenario 1）或 step8 §Risk Assessment（如 baseline 復現旗標 ← step8 R4）
- **17 個 Ubiquitous Language entries 之來源**：每 entry 皆有 ≥ 1 個來源（Knowledge card 或 Onion module path），無「術語膨脹」（無未在 Story / Code / Knowledge 出現之術語）；2 個廢棄別名（`Trial` / `Epoch`）皆有廢棄理由
- **5 個 L1→L2 triggers 之引用來源**：T2.1 (Vernon Ch. 8)、T2.2 (Evans Ch. 14)、T2.3 (Fowler 2004)、T2.4 (Vernon Ch. 3)、T2.5 (Newman 2015) 皆有具名出版來源
- **Seed Correction 1（推翻 Step 0 之 ACL 預測）**：理由完整、影響範圍（Step 5 / 6）明確、L2 升級時機（Phase F §T2.2）已記錄；不是 silent override

**Step 3 掃描：無新增未錨定論述。**

---

## 自我掃描備註（Step 4 — 2026-05-24）

`step4_sdlc_dod.md` 共 5 個 SDLC 階段、29 → 28 個 deliverable（去重後）、17 條量化 DoD 閾值、5 個健康度指標基線；所有量化閾值皆通過 L1 錨定（詳見 step4 §Phase D.1 表）：

- **`implement.md` baseline 來源之閾值**：INVEST ≥ 90%、Code Review 100%、Static analysis 0 嚴重、SAST 0 critical、Domain 覆蓋率 ≥ 80%、SLA 99.9%、MTTR < 1h、CI < 15 分鐘、Domain unit < 5s、Mock = 0、零停機 rollback ≥ 24h（共 11 條）
- **Step 1 Gherkin / step8 假說來源之閾值**：BLEU-1 ≥ 4 pp（Story 5 §Scenario 1 + step8 H1）、bootstrap CI n=1000（Story 5 + UC-6 + invariant 2 of `EvaluationRun`）、Brain4FMs subject 100% 對應（Story 7 + invariant 4 of `EvaluationRun` + [[P118]]）、BCI-IV-2a Cohen's κ ≥ 2 pp（Story 7 §Scenario 2）、預訓練 ≤ 700 H100h / 1 epoch（UC-2 §Postconditions + step8 IN-scope budget）、`from_pretrained` 載入 ≤ 5 分鐘（Story 4 §Scenario 2）、GRL MTTR < 1h（UC-8 §Scenario 2）（共 7 條）
- **範圍守界**：未越界至 Step 5（per-layer 測試金字塔、CI/CD topology、監控 dashboard 細節）或 Step 6（sprint 排程、iteration cadence、story 排序）；所有跨界事項以「*（細節留 Step 5 / 6）*」明示劃界
- **Rule 1 遵守**：未產出任何程式碼或程式碼骨架
- **Rule 6 遵守**：全檔繁體中文；SDLC 英文術語（Requirements Engineering / System Design / Implementation / Testing / Deployment & Operations / Definition of Done）首次出現附繁中 gloss

**Step 4 掃描：無新增未錨定論述。**

---

## 自我掃描備註（Step 5 — 2026-05-24）

`step5_devops_strategy.md` 共 4 層 per-Onion 測試金字塔 + 1 個 layer-change-to-pipeline mapping（7 條觸發規則）+ 8 stages 之 Full Pipeline + 1 個明確 deployment strategy（trunk-based）+ 9 個量化健康度指標 + 1 個 Seed Correction（3 confirmed / 5 refined / 0 overturned）；所有量化閾值與工具選擇皆通過 L1 錨定（詳見 step5 §Phase E.1 表）：

- **`references/test_pyramid_per_layer.md` L1 來源之閾值**：Domain ≥ 90% 行覆蓋 / < 5 秒 full suite / 0 mocks；Application ≥ 80% 行覆蓋 / < 30 秒 / mock ABC only；Adapter ≥ 60% 行覆蓋 / < 5 分鐘 / 整合 sandbox；Framework critical path ≥ 30% / < 10 分鐘 smoke（共 12 條）
- **`references/cicd_pipeline_patterns.md` 來源之選擇**：trunk-based deployment（1–5 dev + L1 + research cadence）+ 8-stage Full pipeline 結構 + < 15 分鐘總目標（共 3 條）
- **`references/health_metrics_baseline.md` + DORA 來源之指標**：MTTR < 1h / SLA ≥ 99.9% / Error Rate < 0.1% / Deploy Freq ≥ 1/月 / Lead Time < 1 週 / Change Failure Rate < 15%（共 6 條，其中 4 條為 DORA Four Key Metrics）
- **Step 1/2/3/4 上游來源之引用**：17 條 invariant negative test（step3 §Phase C）+ 20+ BDD scenarios（step1 之 8 story × 2 + 4 UC main flow）+ `from_pretrained` 載入 ≤ 5 分鐘（Story 4 §Scenario 2）+ GRL 監控 callback（UC-8 §Scenario 2 + [[P144_NeuroLM]]）+ 700 H100h budget（UC-2 §Postconditions + step8 §IN-scope）+ Brain4FMs subject 對應（Story 7 + [[P118]]）+ 依賴規則 0 violations（step2_dependency_check 之 42 modules baseline）（共 7 條）
- **工具鏈選擇之社群標準來源**：`pytest` / `hypothesis` / `pytest-bdd` / `pytest-cov` / `testcontainers` / `responses` / `unittest.mock` / `factory_boy` / `import-linter` / `ruff` / `mypy` / `bandit` / GitHub CodeQL / W&B / Sentry / PagerDuty / UptimeRobot / GitHub Actions 皆為對應分層之 Python / DevOps 社群標準（per `references/test_pyramid_per_layer.md` § Tools by language + `references/health_metrics_baseline.md` § Tooling），無 fabricated 工具名
- **範圍守界**：未越界至 Step 4（本檔不重寫 SDLC 矩陣 / DoD，僅 reference）或 Step 6（sprint 排程未產出）；H100 cluster 之 700 H100h 預訓練明示不於 CI 跑（屬主團隊手動 / scheduled job）
- **Rule 1 遵守**：未產出任何測試程式碼、CI YAML、Docker file、shell script；「範例斷言」欄位以自然語言敘述判準
- **Rule 6 遵守**：全檔繁體中文；DevOps 英文術語（Test Pyramid / CI/CD / DORA / MTTR / SLA / Trunk-Based / Blue-Green / Canary / Lead Time / Change Failure Rate / ACL）首次出現附繁中 gloss
- **Seed Correction 完整性**：3 條 Confirmed + 5 條 Refined + 0 條 Overturned；與 Step 3 §Seed Correction 1（ACL 不引入）保持交叉一致

**Step 5 掃描：無新增未錨定論述。**

---

## 自我掃描備註（Step 6 — 2026-05-24）

`step6_sprint_plan.md` 共 19 個可排程單元、11 環 critical path、14 個 engineering sprint（外加 12 個 writing sprint 不在本檔範圍）、4 個 engineering epic、7 個全期健康度指標 + 5 個 sprint-specific 指標、1 個 Seed Correction（4 confirmed / 4 refined / 1 overturned）；所有聲明皆通過 L1 錨定（詳見 step6 §Phase E.1 表）：

- **19 個可排程單元之來源**：8 個原 Story（per `step1_user_stories.md`）+ 15 個 UC 子 Story（per `step1_use_cases.md` 之 UC-1.* / UC-2.* / UC-6.* / UC-8.* §「預估拆解」表）；去重後 19 個（原 Story 1 / 2 / 6 / 8 已被各自 UC 取代）。無新發明 story
- **依賴關係之來源**：依 `references/story_sequencing_rules.md` 5 個 heuristic + UC §Preconditions / §Main Success Flow / §Open Questions 明示之依賴文字 + Step 3 §Phase C 4 個 aggregate root 之邊界判定，無無源依賴
- **Critical path 之計算**：DAG 拓樸排序之 longest-path 結果，11 環非主觀挑選（每一環皆為硬依賴），不在 critical path 上之 Story 4 / 7 / 8.* 已明示為平行分支
- **14 個 sprint goal 之 demo-able 來源**：每個 sprint 之 "Sprint Review Demo" 條目皆對應至 Step 1 Gherkin Scenario（如 Sprint 3 之「1% 子集端到端」對應 UC-1 §Scenario 1）或 Step 4 DoD 量化指標（如 Sprint 10 之「from_pretrained ≤ 5 分鐘」對應 Story 4 §Scenario 2）
- **7 條全期健康度指標來源**：5 條來自 Step 4 Phase C baseline（Domain 覆蓋率 / GRL MTTR / CI < 15min / SLA / Domain unit < 5s）+ 2 條來自 `references/iteration_feedback_hooks.md` § Per-sprint metrics baseline（Sprint completion rate / Code Review turnaround）
- **5 條 Sprint-specific 指標來源**：subject-level split leakage（UC-1 §Scenario 1 + Step 3 invariant 1 of `CorpusUnificationJob`）/ GRL false-positive（UC-8 §EF-3）/ H100h 預算消耗率（UC-2 §Postconditions + step8 §IN-scope budget）/ BLEU-1 H1 增益（Story 5 §Scenario 1 + step8 H1）/ 消融 H2 驗證（Story 6 §Scenario 2）
- **Velocity 校準策略之來源**：依 `references/sprint_estimation_templates.md` § "Velocity calibration" 之 Sprint 1 不預測 / Sprint 2 = Sprint 1 actual / Sprint 3+ rolling average；明示「velocity TBD until Sprint 2」避免 fabricated 數字（per Anti-pattern「Setting velocity targets before measuring」）
- **Sprint Ceremony 50/30/90 配置來源**：依 `references/iteration_feedback_hooks.md` § "Scale calibration" 之 L1 standard cadence；無自創 ceremony 長度
- **4 條 Refined + 1 條 Overturned Seed Correction**：每條皆引用 Step 0 §Agile Seed 原文之具體文字並標明 Step 6 §Phase B / §Phase A 之對應節
- **Seed Correction 3（音素對齊不是 critical path 首環）之推翻理由**：四個論據（UC-1 §Main Success Flow 步驟順序 + `CorpusUnificationJob` invariants 不依賴 phoneme-onset + Story 1.3 / 1.4 之獨立性 + minimum-viable-pretraining-tensor 鏈定義）皆引用具體上游 artifact，非主觀判斷
- **與 Step 3 / Step 5 交叉一致性檢核**：
  - 未排入 ACL 開發 sprint，符合 Step 3 Seed Correction 1 之「Step 6 不需排入 ACL sprint」
  - Sprint 5 之 W&B 監控通道與 Step 5 Phase C 之 9 個指標對齊（時程化 vs 規格化分工）
- **範圍守界**：未越界至 Step 4（不重寫 SDLC 矩陣）/ Step 5（不重寫測試金字塔或 CI/CD 拓撲）/ `/journal`（sprint 15–26 writing 期明示移交）
- **Rule 1 遵守**：未產出任何程式碼 / 排程腳本 / Jira tickets / 工程腳本；所有 deliverable 以自然語言敘述
- **Rule 6 遵守**：全檔繁體中文；Agile 英文術語（Sprint / Epic / Story Point / critical path / planning poker / backlog / Sprint Review / Sprint Retrospective / Sprint Planning / Velocity / Bounded Context 等）首次出現附繁中 gloss 或保留原文與 ID

**Step 6 掃描：無新增未錨定論述。**
