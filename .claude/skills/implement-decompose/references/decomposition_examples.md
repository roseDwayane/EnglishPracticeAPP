# Worked Examples — Hypothesis → Three Dimensions + Seeds

Three end-to-end examples spanning different domains. Use these as patterns when you're unsure how to phrase a dimension paragraph or a Seed.

The examples are in 繁中 because that's what the actual outputs look like. The English commentary explains the choices for Claude's benefit.

---

## Example 1 — LEM / EEG-to-Language Decoding (the LargeEEGModel satellite case)

**Hypothesis excerpt**: "SAPL-EEG — Speech-Aligned Population-scale EEG-Language model, jointly optimized via phoneme-onset-aware masking, subject-adversarial loss, and EEG-text contrastive alignment over 1.5M samples."

**Knowledge anchors retained**: B04_LEM_system (3), F20-F26 (3 each), A09, L04, D15, E12 (2 each).

### Three dimensions

```markdown
## 三維度拆解

### 功能需求維度
本系統服務 [[B04_LEM_system]] 鎖定之 EEG-to-language 解碼研究者，他們面臨「cross-subject decoding 普遍塌陷至 0.11 標準化準確率」之核心困境
([[L04_LEM_Eval_Pretraining_Feedback_Failure]])。SAPL-EEG 提供統一預訓練 checkpoint，使下游研究者
能以小時級成本複現並 fine-tune 至自家 imagined-speech 任務，將原本需週級之自訓練流程降至天級。
價值錨點：[[F25_LEM_Evaluation_Benchmarking]] 所述之 cross-subject 評估硬閾值（DVI ≥ 8.0）。

### 系統架構維度
核心領域邏輯：phoneme-onset masking 演算法（[[F22_LEM_Pretraining_Objective]]）、
subject-adversarial loss formulation（[[F23_LEM_Channel_Flexibility]]）、
EEG-text contrastive alignment 數學定義（[[A09_FOOOF_to_SSM_Mapping]] 的延伸）。
應用層協調：六個語料集之 ETL pipeline（[[F20_LEM_Pretraining_Data_Engineering]]）、
評估 harness（[[F25_LEM_Evaluation_Benchmarking]]）。
基礎設施層預期需要 PyTorch + HuggingFace + DeepSpeed，但具體框架選型留給 Step 2 framework survey 決定。

### 工程過程維度
需求橫跨完整五階段 SDLC，三個非典型風險：
(a) 多語料集 IRB 授權（[[F20_LEM_Pretraining_Data_Engineering]]）使需求工程階段必須提早與法務介入；
(b) 跨受試者評估（[[L04_LEM_Eval_Pretraining_Feedback_Failure]]）在傳統 CI 環境難以重現，
系統測試階段需要設計 representative subset 的 smoke benchmark；
(c) 預訓練 run 預期需要數週 GPU 時間，部署維運階段必須有 checkpoint streaming 機制，
否則一次失敗成本過高。
```

### 2D Intuitive Seeds

```markdown
## 2D Intuitive Seeds

> ⚠️ 本段為 LLM 初步直覺，可能含幻覺；正式版在 Step 3/5/6 完成。

### DDD Seed（需求 × 架構）
直覺粗估 3 個 Bounded Context：(1) Pretraining Pipeline（資料 + 目標），
(2) Evaluation Harness（基準 + 跨受試者），(3) Checkpoint Distribution
(derived from [[F20_LEM_Pretraining_Data_Engineering]] + [[F25_LEM_Evaluation_Benchmarking]] + [[F24_LEM_Post_Pretraining_Deployment]])

→ Refined in `step3_ddd_model.md` §Bounded Contexts

### DevOps Seed（架構 × 過程）
直覺粗估：核心 SSL 演算法可純單元測試（毫秒級，零 mock）；
評估 harness 必須 mock multi-corpus loader（秒級）；
完整預訓練不入 CI，僅做 1-epoch smoke run (derived from [[L04_LEM_Eval_Pretraining_Feedback_Failure]])

→ Refined in `step5_devops_strategy.md`

### Agile Seed（需求 × 過程）
直覺粗估 3 個 sprint：Sprint 1 = 資料 ETL + smoke 預訓練（INVEST S=4），
Sprint 2 = 三個 SSL 目標各自 ablation（S=2，可能太大需拆），
Sprint 3 = 跨受試者評估 + checkpoint release (derived from hypothesis 三個 RQ)

→ Refined in `step6_sprint_plan.md`
```

**Why this works:**
- Every domain claim has a `[[CARD]]` anchor (L1)
- Seeds use `derived from` lineage (L2)
- The three dimensions don't repeat each other — Functional says *who/why*, Architecture says *what computes what*, Process says *how it ships*
- Seeds explicitly flag uncertainty ("可能太大需拆")

---

## Example 2 — Web Backend (a different domain to show the pattern generalizes)

**Hypothesis excerpt** (hypothetical): "Build a self-serve subscription management portal where SaaS customers can change plan, view invoices, and manage seats without contacting support."

**Knowledge anchors retained**: B_billing_domain (3), F_stripe_integration (3), P_user_seat_model (2).

### Three dimensions

```markdown
### 功能需求維度
本系統服務 [[B_billing_domain]] 鎖定之 SaaS 付費客戶之 admin 角色。
他們目前必須開 support ticket 才能改方案或加 seat，平均等待 18 小時 ([[P_user_seat_model]])，
直接影響 NRR (Net Revenue Retention)。Self-serve portal 將此操作降至 < 5 分鐘並 24/7 可用。

### 系統架構維度
核心領域邏輯：subscription state machine（plan transitions 之合法 / 非法路徑）、
proration 計算（[[B_billing_domain]] §3.2）、seat allocation 規則。
應用層協調：portal use cases（change plan、download invoice、add seat）。
基礎設施層需要 Stripe API 與 webhook ([[F_stripe_integration]])，
具體 web framework 留給 Step 2。

### 工程過程維度
需求橫跨完整五階段，兩個非典型風險：
(a) Stripe webhook 為非冪等事件源，系統測試階段必須驗證 retry / dedup 行為；
(b) 涉及金流，部署維運必須有 audit log + 不可變 transaction history ([[B_billing_domain]])。
```

### Seeds

```markdown
### DDD Seed
直覺粗估 2 個 Bounded Context：Subscription Lifecycle 與 Payment Integration
(derived from [[B_billing_domain]] + [[F_stripe_integration]])
→ Refined in `step3_ddd_model.md`

### DevOps Seed
直覺：Subscription state machine 可純單元測試；Stripe integration 必須 mock；
proration 計算需要 property-based testing
→ Refined in `step5_devops_strategy.md`

### Agile Seed
直覺粗估 4 個 sprint：MVP (change plan) → Invoices → Seat management → Audit & polish。
故事間多為弱依賴（INVEST I=4），可平行分組
→ Refined in `step6_sprint_plan.md`
```

---

## Example 3 — Data Pipeline (third domain pattern)

**Hypothesis excerpt** (hypothetical): "Replace nightly batch ETL with streaming pipeline so downstream BI dashboards reflect changes within 5 minutes."

(Abbreviated — same structure as above, just shows the pattern works in pure-engineering domains too.)

```markdown
### 功能需求維度
本系統服務 [[B_data_consumers]] 中之 BI 分析師。
目前 dashboard 落後實際業務 16-24 小時，主因為 nightly batch ETL ([[P_etl_arch]])。
streaming pipeline 將延遲降至 < 5 分鐘，使日內決策成為可能。

### 系統架構維度
核心領域邏輯：event-to-fact transformation、watermarking、late-data handling.
應用層：source connectors、sink writers、schema evolution.
基礎設施：預期 Kafka + Flink 或 Pulsar + Spark Structured Streaming，待 Step 2 決定。

### 工程過程維度
五階段全經，三大風險：
(a) 既有 batch dashboard 不能斷線，需 dual-write 過渡期；
(b) 流式系統的 exactly-once 在系統測試難重現；
(c) 部署維運必須有 lag monitoring 與 backpressure 告警。
```

```markdown
### DDD Seed
2 個 Bounded Context: Ingestion Pipeline + Serving Layer
(derived from [[P_etl_arch]])
→ Refined in `step3_ddd_model.md`

### DevOps Seed
Transformation 邏輯可單測；end-to-end 必須 staging 環境跑（不入 CI 主線）；
延遲指標必須有 SLO 守護
→ Refined in `step5_devops_strategy.md`

### Agile Seed
Sprint 1 = 單一 stream 端到端打通；Sprint 2 = schema evolution + late data；
Sprint 3 = 切流量 + 退役 batch
→ Refined in `step6_sprint_plan.md`
```

---

## Patterns you can lift

- **First sentence of each dimension paragraph** establishes the persona / scope / process scope. Don't bury this.
- **Cite domain claims, not process claims.** "Multi-IRB" needs an anchor; "SDLC has 5 stages" doesn't.
- **Seeds confess uncertainty.** "可能太大需拆" / "predict 2-3" / "estimated" — Seeds are honest about being intuitions.
- **Seeds always point forward.** The `→ Refined in stepN_*.md` line is the breadcrumb that lets Step 3/5/6 close the loop.
