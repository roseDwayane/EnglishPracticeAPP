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
