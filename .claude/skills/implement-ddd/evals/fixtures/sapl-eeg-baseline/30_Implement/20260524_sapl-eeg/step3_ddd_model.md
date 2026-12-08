# Step 3 — Domain-Driven Design 模型（SAPL-EEG）

> **上游來源**：
> - `step0_three_dim_decomposition.md`（DDD Seed：3 個 BC 初稿）
> - `step1_user_stories.md` + `step1_use_cases.md`（8 Story、4 UC）
> - `step2_architecture_layers.md` + `step2_dependency_check.md`（PyTorch Lightning + Onion 4 層、42 module）
> - `step0_knowledge_anchors.md`（35 張保留卡片）
> **日期**：2026-05-24
> **產出語言**：繁體中文（Rule 6）
> **DDD 演化等級**：**L1 — Standard**（理由詳見 §0）

---

## §0 DDD 演化等級評估（L0 / L1 / L2）

### 評估準則（rubric）

| 維度 | L0 Sketch | L1 Standard | L2 Full |
|------|-----------|-------------|---------|
| 模組規模 | < 10 模組 / 單一程式 | 10–60 模組 / 多人協作 | > 60 模組 / 跨團隊 |
| Bounded Context 數 | 1（implicit） | 3–6 | > 6 + 跨子網域 |
| 戰術模式 | 僅 Entity / VO | Aggregate Root + Repository + Domain Event | + CQRS + Event Sourcing + Saga |
| 通用語言治理 | 名詞表（讀我即可） | 正式 glossary + 對齊檢核 | 跨團隊 BC-internal glossary + 翻譯層 |
| 上下文映射 | 不需要 | 顯式 Context Map（含 ACL / OHS / Conformist） | + Published Language / Open Host Service 對外協議 |
| 適用情境 | 個人工具、原型 | 研究工程、中型產品 | 企業跨團隊、領域複雜度高 |

### SAPL-EEG 落點

- **模組規模**：Step 2 已盤點 **42 個 module** → 落入 L1 範圍上限
- **協作規模**：本研究團隊單 PI（語音 BCI 研究者）+ 次要 stakeholder（[[P118_Brain4FMs]] 基準維護者）→ 不到 L2
- **戰術模式需求**：UC-1（資料規範化）+ UC-2（聯合預訓練）+ UC-6（消融）+ UC-8（GRL 排程穩定化）皆有明確 **狀態實體**（PretrainingRun、AblationStudy、GRLSchedule）與 **規則**（subject-level split 防洩漏、低對齊置信度保留策略）→ 需要 Aggregate Root 與 Repository，但不需要 CQRS / Event Sourcing
- **通用語言治理需求**：研究領域大量 LEM 文獻術語（[[F22]] 三目標、[[L04]] 回饋線斷裂、[[P124]] channel-as-sentence、[[P144]] GRL 對抗），跨論文用詞分歧 → **需要正式 glossary** 對齊（屬 L1 核心治理）
- **上下文映射需求**：上游語料來源（6 個外部團隊）+ 下游 [[P118_Brain4FMs]] 評估介面 → **需要顯式 ACL 防腐層**（L1 必備）；無對外 published API 需求 → 不到 L2

### 結論

**選擇 L1 — Standard**。理由：

1. 模組規模、戰術模式、語言治理、ACL 需求皆位於 L1 中段
2. L0 不足以處理 GRL 排程狀態變更與 leakage 防護規則
3. L2 之 Event Sourcing / CQRS 對 ML 研究 pipeline 屬於過度工程（無需重播事件、無需讀寫分離）

### 演化觸發條件（何時升級至 L2）

未來若出現以下任一情境，重啟 Step 3 重新評估：

- **T1**：第三方研究團隊正式 fork SAPL-EEG 並要求對外 API / SDK 規範 → 需 **Published Language + Open Host Service** → 升 L2
- **T2**：消融結果衍生超過 3 個獨立子論文，每個子論文需要獨立切分快照與血緣回溯 → 需 **Event Sourcing** 紀錄完整實驗血緣 → 升 L2
- **T3**：跨團隊（如 Brain4FMs 主動接管 SAPL-EEG 預訓練）→ 需 **跨團隊 Context Map + Conformist 協議** → 升 L2

---

## §1 子網域（Subdomains）分類

依 DDD 子網域分類（Core / Supporting / Generic）盤點本系統：

| 子網域 | 類型 | 說明 | 對應 Knowledge 錨點 |
|--------|------|------|---------------------|
| **聯合預訓練配方（Joint Pretraining Recipe）** | **Core** | 三目標聯合最佳化（mask + subj-adv + text-CL）— 此即本論文之原創貢獻，回答 [[F22]] 五範式之未答方法學問題 | [[F22_LEM_Pretraining_Objective]]、[[P144_NeuroLM]]、[[L04_LEM_Eval_Pretraining_Feedback_Failure]] |
| **跨受試者泛化評估（Cross-Subject Generalization Eval）** | **Core** | held-out 受試者 BLEU-1 主結果評估 — 直接驗證假說 H1（≥ 4 pp） | [[F25_LEM_Evaluation_Benchmarking]]、[[L04]] |
| **多語料規範化（Corpus Unification）** | Supporting | 6 語料下載 + 強制對齊 + subject-level split — 必要但非原創（已有 [[F20]] 既有規範） | [[F20_LEM_Pretraining_Data_Engineering]]、[[P152_TUEG]] |
| **GRL 排程穩定化（GRL Schedule Stabilization）** | Supporting | UC-8：對抗損失預熱排程 + 衝突偵測 — 緩解既有風險（[[P144]] 先例）但非原創方法 | [[P144_NeuroLM]] |
| **基準相容性（Benchmark Compatibility）** | Supporting | Brain4FMs 切分相容、Cohen's κ / event_f1 — 服務次要 stakeholder | [[P118_Brain4FMs]]、[[F25]] |
| **模型發佈（Model Distribution）** | Generic | HF Hub upload、SHA256、README — 業界通行做法 | [[F24_LEM_Post_Pretraining_Deployment]] |
| **訓練基礎設施（Training Infrastructure）** | Generic | 4×H100、DDP、checkpoint I/O、logging — 工程基礎能力 | （無對應 LEM 卡片，純工程） |

**Core 子網域聚焦原則**：本團隊精力應集中於 Joint Pretraining Recipe + Cross-Subject Eval 兩個 Core；其他 Supporting / Generic 子網域應以最小投入完成（例如直接重用 Lightning + HF + MNE 之既有能力，不自行重新發明）。

---

## §2 Bounded Contexts（界限上下文）

本系統劃分為 **4 個 Bounded Context**（從 Step 0 種子之 3 個微調而來，新增 **Model Distribution** 獨立 BC，因 [[F24]] 之 setup-agnostic 發佈目標屬獨立 stakeholder 服務）：

### BC-1：Corpus Preparation Context（語料準備上下文）

- **子網域類型**：Supporting
- **責任邊界**：6 語料下載 / 強制對齊 / 64 ch 規範化 / subject-level split / WebDataset 寫出
- **對應 UC / Story**：UC-1（語料統一）、Story 3 通道規格部分
- **對應 Onion module**：
  - Domain：`domain/eeg_segment.py`、`domain/channel_layout.py`、`domain/phoneme_onset.py`、`domain/subject_split_rule.py`、`domain/phoneme_alignment_rule.py`
  - Application：`usecase/corpus_unify_pipeline.py`、`usecase/abstract_loader.py`
  - Adapter：`adapter/mne_raw_loader.py`、`adapter/mne_ica_wrapper.py`、`adapter/whisper_aligner_client.py`、`adapter/webdataset_streamer.py`
- **核心不變量（Invariants）**：
  - I1：**subject-level 不洩漏** — train/val/test 三段 `subject_id` 集合兩兩交集為空（[[L04]] 之回饋線修補必要條件）
  - I2：**通道規格收斂** — 任一寫出之 `EEGSegment.channel_layout.n_channels ∈ {16, 23, 64, 128}`
  - I3：**對齊置信度保留** — `low_align_conf == true` 之 segment 不丟棄，僅於採樣時降權

### BC-2：Pretraining Orchestration Context（預訓練編排上下文）

- **子網域類型**：**Core**
- **責任邊界**：三目標聯合損失組裝、GRL λ 排程、~150M 骨幹前向、checkpoint 寫出、損失爆炸偵測
- **對應 UC / Story**：UC-2（主預訓練）、UC-6（消融）、UC-8（GRL 排程）、Story 3（通道 adapter 整合）
- **對應 Onion module**：
  - Domain：`domain/sapl_backbone_spec.py`、`domain/loss_definitions.py`
  - Application：`usecase/sapl_pretrain_pipeline.py`、`usecase/grl_schedule_orchestrator.py`、`usecase/ablation_leave_one_out.py`、`usecase/abstract_storage.py`、`usecase/abstract_text_encoder.py`
  - Adapter：`adapter/hf_tokenizer.py`、`adapter/wandb_logger.py`、`adapter/local_checkpoint_storage.py`
  - Framework：`infra/torch/sapl_transformer_impl.py`、`infra/torch/criss_cross_attention.py`、`infra/torch/rotary_embedding.py`、`infra/torch/channel_as_sentence_adapter.py`、`infra/torch/gradient_reversal_fn.py`、`infra/lightning/sapl_module.py`、`infra/lightning/grl_monitor_callback.py`、`infra/lightning/checkpoint_callback.py`
- **核心不變量（Invariants）**：
  - I4：**λ 排程合法** — 任何 step t，`grl_lambda_schedule(t) ∈ [0, λ_max]`（[[P144]] 啟發）
  - I5：**三損失皆有限** — 連續 ≥ 50 step 內若任一損失 NaN/Inf 或梯度 norm > 100×（移動平均），訓練暫停並保存最近合法 checkpoint（UC-8 Scenario 2）
  - I6：**backbone spec 一致性** — `SAPLBackboneSpec.d_model % n_heads == 0` 且 `d_model == d_text`（對比學習需求）
  - I7：**消融完整性** — `AblationStudy` 內含 4 列（full / no-mask / no-adv / no-cl），缺一不視為完整證據（UC-6 Scenario 1）

### BC-3：Evaluation & Benchmark Context（評估與基準上下文）

- **子網域類型**：**Core**（含跨受試者評估）+ Supporting（含 Brain4FMs 相容）
- **責任邊界**：開放詞彙 BLEU-1 評估、bootstrap CI、Brain4FMs Cohen's κ / event_f1、基準復現比對
- **對應 UC / Story**：Story 5（主結果）、Story 7（Brain4FMs 泛化）
- **對應 Onion module**：
  - Domain：`domain/metrics.py`
  - Application：`usecase/eval_open_vocab_pipeline.py`、`usecase/eval_brain4fms.py`
  - Adapter：`adapter/brain4fms_split_reader.py`、`adapter/braindecode_baseline_loader.py`
  - Framework：`scripts/evaluate.py`
- **核心不變量（Invariants）**：
  - I8：**主結果 CI 下界判定** — BLEU-1 之 95% bootstrap CI 下界必須儲存且寫入報告（Story 5 Scenario 1）
  - I9：**基準復現透明** — 若 baseline 復現結果與原論文差 ≥ 3 pp，必須標記 `reproduced_below_paper=true` 並留 footnote（Story 5 Scenario 2）
  - I10：**Brain4FMs 切分相符** — `EvaluationReport.subject_id` 集合與 [[P118_Brain4FMs]] 2026 標準切分 100% 對應（Story 7 Scenario 1）

### BC-4：Model Distribution Context（模型發佈上下文）

- **子網域類型**：Generic
- **責任邊界**：HF Hub 推送、SHA256 計算、README + 授權聲明、第三方一鍵載入驗收測試
- **對應 UC / Story**：Story 4（發佈檢查點）
- **對應 Onion module**：
  - Application：`usecase/release_checkpoint.py`
  - Adapter：`adapter/hf_hub_uploader.py`、`adapter/local_checkpoint_storage.py`
  - Framework：`scripts/release.py`
- **核心不變量（Invariants）**：
  - I11：**發佈完整性** — 公開 repo 必含三檔（`pytorch_model.bin`/`safetensors`、`config.json`、`fine_tune_example.py`）+ README（含 SHA256、H100 小時、語料清單、授權）
  - I12：**第三方煙霧測試通過** — `from_pretrained(...)` + 1 step fine-tune 於 CI 中跑通

---

## §3 Aggregate Root（聚合根）規格

L1 戰術模式：每個 BC 內標出 **1–2 個聚合根**，附其 **不變量** 與 **生命週期狀態**。

### AR-1：`PretrainingTensorSet`（屬 BC-1）

- **目的**：作為 UC-1 統一張量集之一致性邊界 — 整個 tensor set + manifest + metadata 三檔必須原子化產出或重做
- **聚合內實體 / 值物件**：
  - Entity：`PretrainingTensorSet`（聚合根，含 `tensor_set_id`、`version`、`status`、`created_at`、`sha256`）
  - VO：`CorpusManifest`、`SplitManifest`、`EEGSegment[]`、`ChannelLayout`、`PhonemeOnset[]`
- **不變量（enforced by AR）**：
  - I1（subject-level 不洩漏，§2 BC-1 同條）
  - I2（通道規格收斂）
  - I3（對齊置信度保留）
  - I-AR1.1：`status == "published"` 之後不可變；任何修改須產出新 version
- **生命週期狀態**：`drafting → leakage_check_pending → published`（若 EF-3 失敗 → `experimental`）
- **Repository**：`AbstractPretrainingTensorSetRepository`（位於 Application 層 `usecase/abstract_storage.py` 擴充）
- **對應 UC**：UC-1 主流程步驟 1–9

### AR-2：`PretrainingRun`（屬 BC-2）

- **目的**：作為單次 700 H100h 預訓練運行之一致性邊界 — 一次運行從啟動到 checkpoint 寫出視為一筆完整事務
- **聚合內實體 / 值物件**：
  - Entity：`PretrainingRun`（聚合根，含 `run_id`、`backbone_spec`、`objective_set: {mask, subj_adv, text_cl}`、`status`、`current_step`、`h100_hours_consumed`）
  - VO：`SAPLBackboneSpec`、`GRLScheduleConfig`、`LossSnapshot[]`、`CheckpointArtifact`
- **不變量（enforced by AR）**：
  - I4（λ 排程合法）
  - I5（三損失皆有限）
  - I6（backbone spec 一致性）
  - I-AR2.1：`objective_set` 非空（至少含 1 個目標；消融時可為 2 個）
  - I-AR2.2：`h100_hours_consumed` 單調遞增且 ≤ 預算上限（[[P135_LaBraM]] informed default = 700h）
- **生命週期狀態**：`initialized → warming_up → training → paused_loss_explosion → resumed → completed | aborted`
- **Repository**：`AbstractPretrainingRunRepository`（save / load checkpoint、log metric）
- **Domain Event**（L1 簡化版，僅記錄不發 message bus）：
  - `LossExplosionDetected`（UC-8 Scenario 2 觸發）
  - `GRLConflictDetected`（UC-2 Scenario 2 觸發）
  - `CheckpointSaved`（每 N step 觸發）

### AR-3：`AblationStudy`（屬 BC-2）

- **目的**：作為 UC-6 三組留一消融之一致性邊界 — 必須 4 列（full / no-mask / no-adv / no-cl）全完成才視為完整證據
- **聚合內實體 / 值物件**：
  - Entity：`AblationStudy`（聚合根，含 `study_id`、`baseline_run_id`（指向 AR-2）、`leave_out_objectives: list[str]`、`rows: dict[str, AblationRow]`、`status`）
  - VO：`AblationRow`（含 metric_name、value、ci_low、ci_high）
- **不變量（enforced by AR）**：
  - I7（消融完整性）
  - I-AR3.1：每列 metric 必含 95% bootstrap CI（n=1000）
- **生命週期狀態**：`scheduled → running → partial → completed`
- **Repository**：`AbstractAblationStudyRepository`

### AR-4：`EvaluationReport`（屬 BC-3）

- **目的**：作為單次評估之一致性邊界 — 主結果與基準復現結果應同時可查（避免事後修飾）
- **聚合內實體 / 值物件**：
  - Entity：`EvaluationReport`（含 `report_id`、`task: Literal["open_vocab", "bci_iv_2a", "tuh"]`、`checkpoint_id`、`results: dict`、`baseline_results: dict`、`subject_ids: set[str]`）
  - VO：`MetricResult`（含 value + CI + footnote）
- **不變量（enforced by AR）**：
  - I8（CI 下界寫入）
  - I9（基準復現透明 footnote）
  - I10（Brain4FMs 切分相符）
- **生命週期狀態**：`pending → computed → published`
- **Repository**：`AbstractEvaluationReportRepository`

### AR-5：`CheckpointRelease`（屬 BC-4）

- **目的**：作為單次 HF Hub 發佈之一致性邊界 — 三檔 + README + 第三方驗證一起發佈或一起回滾
- **聚合內實體 / 值物件**：
  - Entity：`CheckpointRelease`（含 `release_id`、`hub_repo_url`、`sha256`、`license`、`smoke_test_status`）
  - VO：`ReleaseArtifact`（檔名 + size + sha256）
- **不變量（enforced by AR）**：
  - I11（發佈完整性）
  - I12（煙霧測試通過）
- **生命週期狀態**：`drafting → uploading → smoke_testing → published | rolled_back`
- **Repository**：`AbstractCheckpointReleaseRepository`

---

## §4 Context Map（上下文映射）

```
┌────────────────────────────────┐
│  External Corpus Providers     │  ← 6 個外部團隊（TUEG / Chisco / KARA-ONE / ...）
│  (Upstream, Conformist)        │
└──────────┬─────────────────────┘
           │ raw EEG + metadata
           │ Anti-Corruption Layer：adapter/mne_raw_loader.py
           ▼
┌────────────────────────────────┐
│  BC-1 Corpus Preparation       │
│  (Supporting Subdomain)        │
└──────────┬─────────────────────┘
           │ PretrainingTensorSet (published)
           │ Open Host Service：WebDataset / HDF5 streaming
           ▼
┌────────────────────────────────┐
│  BC-2 Pretraining Orchestration│ ◄─────────┐
│  (Core Subdomain)              │           │
└──────────┬─────────────────────┘           │
           │ CheckpointArtifact              │ GRL λ schedule
           │ Customer/Supplier               │ feedback
           ▼                                 │
┌────────────────────────────────┐           │
│  BC-3 Evaluation & Benchmark   │           │
│  (Core + Supporting)           │           │
└──────────┬─────────────────────┘           │
           │ EvaluationReport (verified)     │
           ▼                                 │
┌────────────────────────────────┐           │
│  BC-4 Model Distribution       │           │
│  (Generic Subdomain)           │           │
└──────────┬─────────────────────┘           │
           │ ReleaseArtifact                 │
           │ Published Language:             │
           │ HF Hub manifest schema          │
           ▼                                 │
┌────────────────────────────────┐           │
│  External: HF Hub +            │           │
│  Brain4FMs Benchmark           │           │
│  (Downstream, OHS Conformist)  │           │
└──────────┬─────────────────────┘           │
           │ Brain4FMs 2026 split JSON       │
           │ Anti-Corruption Layer:          │
           │ adapter/brain4fms_split_reader  │
           └─────────────────────────────────┘
                  (回流至 BC-3 評估)
```

### 關係類型逐一說明

| 關係 | 上游 | 下游 | 模式 | 實作位置 |
|------|------|------|------|----------|
| R1 | External Corpus Providers | BC-1 | **Anti-Corruption Layer（ACL）+ Conformist** | `adapter/mne_raw_loader.py` 將 MNE `Raw` / `Epochs` 轉為純 `EEGSegment` dataclass，避免外部資料模型污染 Domain |
| R2 | BC-1 | BC-2 | **Customer/Supplier**（BC-2 為 customer） | `usecase/corpus_unify_pipeline.py` 之輸出由 BC-2 之 `usecase/sapl_pretrain_pipeline.py` 透過 ABC 消費；BC-1 必須優先服務 BC-2 之 schema 需求 |
| R3 | BC-2 | BC-3 | **Customer/Supplier**（BC-3 為 customer） | checkpoint 透過 `AbstractCheckpointStorage` 傳遞；BC-3 不知道 BC-2 之內部訓練細節，僅消費 checkpoint |
| R4 | BC-2 ↔ UC-8 GRL 排程 | BC-2 內部 | **Shared Kernel（在同 BC 內）** | `domain/loss_definitions.grl_lambda_schedule` 與 `infra/lightning/grl_monitor_callback.py` 共用此函式 |
| R5 | BC-3 → External Brain4FMs | External | **Conformist** | BC-3 完全採用 [[P118_Brain4FMs]] 2026 切分格式（不嘗試改變上游），透過 `adapter/brain4fms_split_reader.py` ACL 對外隔絕 |
| R6 | BC-4 → External HF Hub | External | **Open Host Service（OHS）+ Published Language** | `adapter/hf_hub_uploader.py` 遵守 HF Hub 之 manifest schema（published language），對下游團隊提供 setup-agnostic 一鍵載入介面（OHS） |

### 關鍵 ACL 決策（防腐層）

1. **R1 ACL（MNE → Domain）**：`mne.Raw` 是 fat-entity，攜帶外部檔案 reference + memmap + metadata dict。`adapter/mne_raw_loader.py` 將其在邊界拆解為純 `EEGSegment` dataclass — 詳見 Step 2 §衝突 4
2. **R5 ACL（Brain4FMs split → Domain）**：[[P118_Brain4FMs]] 切分 JSON 採其自有 schema（subject_id 命名規則、split key 名稱）；ACL 將其映射為 BC-3 內部之 `SubjectSplit` VO
3. **R6 OHS（Domain → HF Hub）**：發佈時 BC-4 採 HF Hub 之 `config.json` schema（即 Published Language），不暴露 Domain 內部之 `SAPLBackboneSpec` 全部欄位 — 僅輸出 stakeholder 需要的子集

---

## §5 Ubiquitous Language（通用語言）術語表

> **治理範圍**：本術語表涵蓋四個 BC 之共享詞彙；BC 內部專用詞另列於各 BC 之 internal glossary（本文件未展開，留至 L2 升級觸發時補）。
> **對齊原則**：每個術語 ↔ 至少一張 Knowledge 卡片或一個 Step 2 衝突點。

### 5.1 BC 共享術語

| 術語（中 / 英） | 定義 | 同義詞 / 易混淆詞 | Knowledge 錨點 |
|----------------|------|-------------------|----------------|
| **EEG 段（EEG Segment）** | 來自單一受試者、單一時段、規範化至 64 ch / 256 Hz 之連續 EEG 訊號片段 | ≠ `mne.Epochs`（後者為框架物件，前者為純 dataclass） | [[F20]]、[[F23]]、Step 2 衝突 4 |
| **通道規格（Channel Layout）** | 一個 EEGSegment 之通道數 + 通道名稱 + 3D 位置 + mask 描述。允許值 ∈ {16, 23, 64, 128} | ≠ montage（後者為硬體電極佈局；前者為邏輯映射） | [[F23]]、[[P124]]、[[P116]] |
| **音素起始（Phoneme Onset）** | 一段 EEG 上強制對齊後標註之音素開始時間 + 對齊置信度 | ≠ event marker（後者可能為任何刺激事件） | [[F22]]、[[L04]] |
| **低對齊置信度（Low Align Confidence）** | Whisper-Forced-Aligner 對某 segment 之 confidence < 0.7 | ≠ 對齊失敗（後者為 segment 完全無對齊；前者為對齊但不確定） | [[L04]] 回饋線斷裂之症狀延伸 |
| **受試者層級切分（Subject-level Split）** | train/val/test 三段之 `subject_id` 集合兩兩不重疊之切分方式 | ≠ trial-level split（後者允許同 subject 之不同 trial 跨切；本系統嚴禁） | [[L04]]、[[F20]] |
| **聯合預訓練配方（Joint Pretraining Recipe）** | L_mask + L_subj-adv + L_text-CL 三目標同時最佳化之策略 | ≠ multi-task fine-tune（後者為下游 fine-tune；前者為 SSL 預訓練） | [[F22]]、[[P137]]、[[P144]]、[[P114]] |
| **跨受試者不變性（Cross-subject Invariance）** | 模型對 subject_id 條件下表現一致的能力（measured by L_subj-adv 收斂與 held-out 受試者表現） | ≠ subject normalization（後者為輸入端規範化；前者為表示層性質） | [[P144]]、[[L04]] |
| **GRL（Gradient Reversal Layer）** | 反向梯度層，使主幹學習 subject-invariant 表示 | ≠ adversarial example（後者為輸入擾動；前者為梯度操作） | [[P144]] |
| **λ 排程（Lambda Schedule）** | GRL 權重 λ 隨訓練步數變化之函數，含 warmup / 上限 / 衝突偵測 | ≠ learning rate schedule | [[P144]] 既有不穩定先例 |
| **三目標互補（Triple-objective Complementarity）** | 三目標同時存在時，每個目標貢獻不可被其他兩目標完全替代之性質（measured by leave-one-out 消融） | ≠ multi-task synergy（更弱概念） | [[F22]] 五範式分化 |
| **預訓練張量集（Pretraining Tensor Set）** | UC-1 產出之單一規範化張量集（含 6 語料 1.5M 樣本聯集） | ≠ dataset（後者為單一語料） | [[F20]] |
| **預訓練運行（Pretraining Run）** | 一次 ≤ 700 H100h 之完整訓練從啟動到 checkpoint 寫出 | ≠ training epoch（後者為運行內單元） | step8 §IN-scope timeframe |
| **消融研究（Ablation Study）** | UC-6 之 leave-one-out 四列對照（full / no-mask / no-adv / no-cl）  | ≠ hyperparameter sweep（後者為調參；前者為目標歸因） | UC-6、[[F22]] |
| **評估報告（Evaluation Report）** | BC-3 產出之單次評估結果（含主指標 + CI + baseline footnote） | ≠ benchmark score（後者為單一數字；前者含上下文） | Story 5 / 7 |
| **檢查點發佈（Checkpoint Release）** | BC-4 產出之公開 HF Hub repo（三檔 + README + 煙霧測試） | ≠ checkpoint save（後者為訓練內部保存；前者為對外發佈） | [[F24]] |
| **基準復現透明（Baseline Reproduction Transparency）** | 復現結果 < 原論文 ≥ 3 pp 時必須標註 footnote 之政策 | ≠ failure to reproduce（後者為事實；前者為政策） | Story 5 Scenario 2 |
| **Brain4FMs 切分相符（Brain4FMs-Split-Compatible）** | EvaluationReport.subject_id 100% 對應 [[P118_Brain4FMs]] 2026 標準切分之性質 | ≠ benchmark compatibility（後者更寬泛） | Story 7、[[P118]] |
| **拔除插頭測試（Unplug Test）** | 一系列「假想拔掉某外部依賴後 Domain 還能跑嗎」之心智實驗 | ≠ chaos engineering（後者為實際斷網） | Step 2 §D2 |

### 5.2 易混淆詞 / 反語言（Avoid）對照

| ❌ 不用 | ✅ 改用 | 理由 |
|--------|--------|------|
| `Epochs` | `EEGSegment` | 前者是 MNE 框架物件，跨層使用會洩漏框架（Step 2 衝突 4） |
| `Dataset` | `PretrainingTensorSet` 或 `CorpusManifest` | 「Dataset」過於泛化，本系統有明確 aggregate 邊界 |
| `Loss` | `mask_objective` / `subject_adversarial_objective` / `text_contrastive_objective` | 「Loss」混淆三個不同目標 |
| `Training` | `PretrainingRun`（聚合根）或 `pretrain` / `fine_tune`（動作） | 「Training」過泛，需區分預訓練與微調 |
| `Result` | `EvaluationReport`（聚合根）或 `MetricResult`（VO） | 「Result」未承載 CI / footnote / 切分對應等必要資訊 |
| `Pipeline` | `corpus_unify_pipeline` / `sapl_pretrain_pipeline` / ... | 「Pipeline」過泛，需指明哪個 Use Case |
| `Model` | `SAPLBackboneSpec`（規格） + `SAPLTransformer`（impl） | 區分 Domain spec 與 Framework impl（Step 2 衝突 1） |
| `Test set` | `held-out subjects`（受試者層級） | 強調 subject-level split 而非 trial-level（[[L04]] 防洩漏） |

---

## §6 Domain Events（領域事件，L1 輕量版）

> 注意：本系統未採 Event Sourcing；以下事件僅作 **記錄與 callback 觸發** 用，不發送 message bus（L2 升級時可改為事件驅動）。

| Event | 觸發來源 | 訂閱者 | 用途 |
|-------|---------|--------|------|
| `LossExplosionDetected` | BC-2 `usecase/grl_schedule_orchestrator.py` | `infra/lightning/grl_monitor_callback.py`、`adapter/wandb_logger.py` | UC-8 Scenario 2：暫停訓練、保存最近合法 checkpoint、發告警 |
| `GRLConflictDetected` | BC-2 `usecase/grl_schedule_orchestrator.py` | 同上 | UC-2 Scenario 2：自動降 GRL λ、續訓 |
| `CheckpointSaved` | BC-2 `usecase/sapl_pretrain_pipeline.py` | `infra/lightning/checkpoint_callback.py`、`adapter/local_checkpoint_storage.py` | 觸發 SHA256 計算與遠端鏡像 |
| `PretrainingTensorSetPublished` | BC-1 `usecase/corpus_unify_pipeline.py` | BC-2 `usecase/sapl_pretrain_pipeline.py` 之啟動條件 | UC-1 後置條件達成、UC-2 可啟動 |
| `AblationStudyCompleted` | BC-2 `usecase/ablation_leave_one_out.py` | BC-3 評估報告 + 寫作流程 | UC-6 完整四列對照產出 |
| `EvaluationReportPublished` | BC-3 `usecase/eval_open_vocab_pipeline.py` | BC-4 `usecase/release_checkpoint.py` 啟動條件 | Story 5 達成、Story 4 可啟動 |
| `CheckpointReleased` | BC-4 `usecase/release_checkpoint.py` | 第三方研究團隊（透過 HF Hub webhook） | Story 4 達成 |

---

## §7 L1 與後續 Step 之對接

### 對 Step 5（DevOps）之輸入

- 5 個聚合根 → 對應 CI/CD 階段：
  - `PretrainingTensorSet` 之 leakage check → CI 必跑（DevOps Seed 已提及）
  - `PretrainingRun` 之 GRL 排程預熱 → 夜間 smoke pretrain（10K 樣本）驗證 λ 排程曲線
  - `AblationStudy` 之 4 列完整性 → 報告產出前 gate
  - `EvaluationReport` 之 CI 下界 → 必須在 PR 模板中填寫
  - `CheckpointRelease` 之煙霧測試 → 發佈前 CI 強制 `from_pretrained()` 通過
- Domain Event 之記錄為 DevOps 監控告警之 source（特別是 `LossExplosionDetected` / `GRLConflictDetected`）

### 對 Step 6（Agile Sprint）之輸入

- 4 個 BC × 8 Story（+ 4 UC）= 12 個 backlog 條目，可依 BC 分配 sprint epic：
  - **Epic E1 = BC-1**（Sprint 1–4，UC-1 + Story 3）
  - **Epic E2 = BC-2**（Sprint 5–18，UC-2 + UC-6 + UC-8）
  - **Epic E3 = BC-3 + BC-4**（Sprint 19–26，Story 4 + 5 + 7）
- 對應 critical path：BC-1 published → BC-2 trainable → BC-3 evaluable → BC-4 releasable

### Step 0 種子之差異（記入 `_seed_corrections.md`）

| Step 0 Seed | Step 3 正式版 | 差異原因 |
|-------------|--------------|---------|
| 3 個 BC（Data / Training / Eval） | **4 個 BC**（+ Model Distribution） | [[F24]] setup-agnostic 部署 stakeholder 獨立，且 Story 4 INVEST 評分顯示其可獨立交付（I=3、S=4）→ 應為獨立 BC |
| 未提聚合根 | **5 個 AR** + 12 個不變量 | L1 演化等級要求 |
| 未提 Domain Event | **7 個 Domain Event** | L1 輕量版（記錄用，不發 bus） |
| 「ACL 解耦」泛指 | 顯式列出 **R1 / R5 / R6 三處 ACL** + R6 OHS | Step 2 D1 已盤點所有 adapter 模組，可精確化 |

---

## §8 自我掃描

### L1 錨定檢核

- 4 個 BC 之責任邊界皆引用至少一張 Knowledge 卡片（BC-1 [[F20]] / BC-2 [[F22]][[F26]][[P144]] / BC-3 [[F25]][[P118]] / BC-4 [[F24]]）
- 5 個 AR 之不變量皆對應 Step 1 / Step 2 之具體 Scenario 或衝突點（無 fabricated invariants）
- 18 條共享術語皆有 Knowledge 錨點或 Step 2 衝突 / Step 1 Scenario 對應
- 演化觸發條件 T1 / T2 / T3 皆以**外部觸發**為準（非內部偏好），符合 L1 演化決策原則

### 與 Step 2 一致性檢核

- BC ↔ Onion module 對應表（§2 每個 BC 末段）涵蓋 Step 2 §Phase C 之全部 42 module（除 `domain/exceptions.py` 為跨 BC 共用、`infra/hydra/config_loader.py` + `scripts/*` 為跨 BC entrypoint）
- 5 個 ACL / OHS 決策皆對應 Step 2 §衝突 1–5 之解決方針，無新增灰區

### 演化等級正當性檢核

- L1 選擇之 4 個維度評分均落入 L1 區間（§0 已逐維說明）
- L2 升級觸發條件 T1 / T2 / T3 為**未來事件**，本期不需執行
- L0 不足：UC-8 GRL 排程與 UC-2 主預訓練之狀態管理無法以單純 Entity / VO 涵蓋，需 Aggregate Root 治理（§3 AR-2 之 7 個生命週期狀態）

**結論**：本 step3_ddd_model.md 通過 L1 錨定 + Step 2 一致性 + 演化等級正當性三項檢核。

→ 接續：**Step 5 — DevOps 策略**（`step5_devops_strategy.md`，含本檔 §7 之 CI/CD gate 細節）、**Step 6 — Agile Sprint 規劃**（`step6_sprint_plan.md`，含本檔 §7 之 BC ↔ Epic 對應）。
