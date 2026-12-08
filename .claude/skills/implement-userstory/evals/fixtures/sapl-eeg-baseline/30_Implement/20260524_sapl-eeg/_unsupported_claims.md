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
