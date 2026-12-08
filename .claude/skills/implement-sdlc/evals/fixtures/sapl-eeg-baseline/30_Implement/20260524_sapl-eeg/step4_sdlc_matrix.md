# Step 4 — SDLC 階段 × 交付物 × DoD 矩陣（SAPL-EEG）

> **上游來源**：
> - `step0_three_dim_decomposition.md`（功能 / 架構 / 過程 三維）
> - `step1_user_stories.md`（8 stories）+ `step1_use_cases.md`（UC-1 / UC-2 / UC-6 / UC-8）
> - `step2_architecture_layers.md`（Onion 4 層 + 42 modules）+ `step2_framework_survey.md`（PyTorch Lightning + HF + MNE + Braindecode）
> - `step3_ddd_model.md`（L1 / 3 BC / 4 Aggregate Root / 17 invariants / 17 詞彙）
> **Knowledge 鎖定**：`step0_knowledge_anchors.md`（35 張卡片）
> **日期**：2026-05-24
> **產出語言**：繁體中文（Rule 6）
> **規則底線**：本步驟僅產出規範矩陣，不產出任何程式碼（Rule 1）

---

## 0. 設計意圖（Design Intent）

本 Step 4 的目的：**將 Step 0–3 累積之需求 / 架構 / 領域模型，依 SDLC 七大階段拆分為「交付物（Deliverable）」與「完成定義（Definition of Done, DoD）」**，使下游 Step 5（DevOps / CI/CD）與 Step 6（Sprint 規劃）可以對應到具體可驗收之單元。

矩陣具備三個對齊要求：
1. **L1 錨定**：每個交付物 DoD 至少引用一個 Knowledge `[[CARD_ID]]` 或上游 Step 1–3 之 artifact 段落
2. **Aggregate 不變式映射**：Step 3 之 17 條 aggregate invariants 必須在矩陣中至少由一個 DoD 強制檢核
3. **三 Bounded Context 對齊**：每個交付物標註所屬 BC（C1 / C2 / C3 / X = 跨 context），方便 Step 6 sprint 分流

| BC 代號 | 全名 |
|---|---|
| **C1** | Pretraining Data Engineering Context |
| **C2** | Foundation Model Training Context |
| **C3** | Evaluation & Deployment Context |
| **X** | Cross-context / Infrastructure |

---

## 1. SDLC 七階段定義

依「研究專案 SDLC」變體（非 enterprise SaaS），本專案採以下七階段，對應 `step0_three_dim_decomposition.md` §三 之 12 個月時程：

| # | 階段 | 對應月份 / Sprints | 主要產出類型 |
|---|------|--------------------|--------------|
| **S1** | Requirements & Domain Modeling（需求 + 領域建模） | M0（pre-sprint） | Step 0–3 artifacts（已完成） |
| **S2** | Architecture & Design（架構 + 設計） | M0–M1 / Sprints 1 | Step 2–3 artifacts（已完成）+ 介面契約 |
| **S3** | Data Engineering（資料工程） | M1–M2 / Sprints 1–4 | UC-1 之張量集 + manifest |
| **S4** | Model Implementation & Pretraining（模型實作 + 預訓練） | M3–M6 / Sprints 5–18 | UC-2 / UC-8 / Story 3 之骨幹 + 主結果 checkpoint |
| **S5** | Fine-tuning, Evaluation & Ablation（微調 + 評估 + 消融） | M7–M9 / Sprints 19–22 | Story 5 / 7 + UC-6 之評估報告 |
| **S6** | Release & Deployment（發佈與部署） | M9 / Sprint 22–23 | Story 4 之 HF Hub repo |
| **S7** | Writing, Submission & Maintenance（寫作 + 投稿 + 維護） | M10–M12 / Sprints 23–26 | 論文稿 + 補件回應 |

---

## 2. 完整矩陣（SDLC × Deliverables × DoD）

> 表格欄位：`#` / `階段` / `交付物` / `所屬 BC` / `關聯 Story / UC / Aggregate` / `Definition of Done`（DoD：可驗收條件 + 不變式 + Knowledge 錨點）

### 2.1 S1 — Requirements & Domain Modeling

| # | 階段 | 交付物 | 所屬 BC | 關聯 Story / UC / Aggregate | Definition of Done |
|---|------|--------|---------|----------------------------|---------------------|
| D1.1 | S1 | 三維需求拆解文件 | X | 假說 H1 全域 | 已完成（`step0_three_dim_decomposition.md`），含功能 / 架構 / 過程 三段；每段至少 3 個 `[[CARD_ID]]` 錨點；對應 [[B04_LEM_system]] §6 回饋線 #1。**驗收**：CP0 通過、`step0_implement_session.json.current_step ≥ 0`。 |
| D1.2 | S1 | Knowledge 範圍鎖定清單 | X | — | 已完成（`step0_knowledge_anchors.md`），35 張卡片 + 13 張 ≥3 高相關性；hard gate 通過（≥1 at score 3, ≥3 total）。**驗收**：`hard_gate_passed = true`。 |
| D1.3 | S1 | 8 個 User Stories + 4 個 Use Cases | X | Story 1–8 / UC-1/2/6/8 | 已完成（`step1_user_stories.md` + `step1_use_cases.md`）；每 Story 含 INVEST 評分；S≤2 或 E≤2 升級為 UC；每 UC 含 Main Success Flow + Alternative Flows + Exception Flows + 量化 Acceptance Criteria。**驗收**：每 Story / UC 之「身為」與「以便於」皆有 `[[CARD_ID]]` 錨點。 |
| D1.4 | S1 | 不變式登記表（Aggregate Invariants） | X | 4 Aggregates × 17 invariants | 已於 `step3_ddd_model.md` §Phase C 列示；每條 invariant 對應至少一個 Knowledge 錨點與一個 Story / UC。**驗收**：所有 17 條 invariants 於本 Step 4 §3 表中可定位至少一個下游 DoD 檢核點。 |
| D1.5 | S1 | Ubiquitous Language 詞彙表 v1.0 | X | 17 terms | 已於 `step3_ddd_model.md` §Phase D 列示 17 條術語；每條含繁中定義 + Knowledge 引用 + Onion module 引用。**驗收**：本 Step 4 與下游 Step 5/6 文件用詞 100% 與詞彙表對齊；廢棄別名（`Trial` / `Epoch`）不再出現於新文件。 |

### 2.2 S2 — Architecture & Design

| # | 階段 | 交付物 | 所屬 BC | 關聯 Story / UC / Aggregate | Definition of Done |
|---|------|--------|---------|----------------------------|---------------------|
| D2.1 | S2 | 框架調查 + Primary framework 選定 | X | — | 已完成（`step2_framework_survey.md`），5 個候選框架皆有可驗證 URL；選定 PyTorch Lightning + HuggingFace + MNE + Braindecode；framework_fallback = false。**驗收**：`step0_implement_session.json.step2_primary_framework` 已寫入。 |
| D2.2 | S2 | Onion 4 層對應表 + 衝突點處理 | X | Story 1–8 全域 | 已完成（`step2_architecture_layers.md` §Phase B/C）；列示 42 個 modules 分屬 Domain / Application / Adapter / Framework 4 層；5 個 Conflict Points 各有解決方案。**驗收**：`step2_dependency_check.md` 之依賴規則違反 = 0；Unplug Test 失敗 = 0。 |
| D2.3 | S2 | 3 Bounded Contexts + 4 Aggregate Roots 契約 | X | 全部 | 已完成（`step3_ddd_model.md` §Phase B/C）；每 BC 含「邊界理由 ~80 字」+ Knowledge 錨點 ≥3；每 Aggregate Root 含 invariants + Repository ABC 介面。**驗收**：跨 aggregate 引用一律 ID-only；`Checkpoint` 作為 C2 → C3 之 Value Object 已寫明。 |
| D2.4 | S2 | Repository ABC 介面契約檔 | X | 4 Aggregates | Repository ABC 介面（`get_by_id` / `save` / `list_*`）已於 `step3_ddd_model.md` §Phase C 規範。**DoD**：實作層（C1/C2/C3 之 adapter）皆對該 ABC 提供具體實作；ABC 屬 Application Layer，不得 import 任何具體框架（`torch` / `mne` / `transformers`）。**驗收**：`pytest tests/unit/test_abc_purity.py` 通過（驗證 ABC 模組之 import graph 無框架依賴）。 |
| D2.5 | S2 | DDD 演化觸發訊號表（L1→L2） | X | — | 已完成（`step3_ddd_model.md` §Phase F），列示 T2.1–T2.5 五個觸發訊號 + 當前未觸發理由 + 觸發後變更內容。**DoD**：於 Sprint 規劃啟動、主結果完成、論文 ready 三時點各重跑一次掃描。**驗收**：每次掃描留下 `_evolution_scan_{sprint_id}.md` 記錄。 |

### 2.3 S3 — Data Engineering

| # | 階段 | 交付物 | 所屬 BC | 關聯 Story / UC / Aggregate | Definition of Done |
|---|------|--------|---------|----------------------------|---------------------|
| D3.1 | S3 | 6 語料 raw 下載 + metadata 解析 | C1 | UC-1 步驟 1–3 / `CorpusUnificationJob` | (a) 6 語料 raw 檔已下載並計算 SHA256 寫入 `metadata.json`；(b) hash-based dedup cache 啟用；(c) 含 [[P152_TUEG]] 及其他 5 個語料各自之 sampling_rate / n_channels / subject_id 已解析。**不變式檢核**：若某語料 3 次重試失敗則記錄 `corpus_unavailable` 並設 `partial_corpus = true`（UC-1 EF-1）。**Knowledge 錨點**：[[F20_LEM_Pretraining_Data_Engineering]] / [[P152_TUEG]]。 |
| D3.2 | S3 | resample 至 256 Hz + 64 ch ICA 統一管線 | C1 | UC-1 步驟 4 / Story 3 (資料側) | (a) 全部訊號 resample 至 256 Hz；(b) 經 `mne.preprocessing.ICA` + 空間插值統一至 64 channel layout；(c) 非標準通道數（如 19 ch）採插值補齊並寫入 metadata（UC-1 AF-2）；(d) Adapter 層 `adapter/mne_raw_loader.py` 對外只回傳純 `EEGSegment` dataclass（step2 Conflict 4）。**不變式檢核**：`EEGSegment.sampling_rate == 256`（`CorpusUnificationJob` invariant #2）。 |
| D3.3 | S3 | Whisper-Forced-Aligner 對齊管線 + phoneme-onset 標註 | C1 | UC-1 步驟 5 / `PhonemeOnset` | (a) Adapter `adapter/whisper_aligner_client.py` 實作 `AbstractForcedAligner`；(b) phoneme-onset coverage ≥ 90%；(c) confidence < 0.7 之 segment 標記 `low_align_conf = true` 但不丟棄（UC-1 EF-2 + Story 1 Scenario 2）；(d) 無語音音軌之語料於 manifest 標記 `phoneme_annotation = "absent"`（UC-1 AF-1）。**Knowledge 錨點**：[[F22_LEM_Pretraining_Objective]] / [[L04_LEM_Eval_Pretraining_Feedback_Failure]]。 |
| D3.4 | S3 | Subject-level split + `split_manifest.json` | C1 | UC-1 步驟 6 / `SubjectSplit` invariant | (a) `domain/subject_split_rule.py::split_by_subject` 純函式實作完成；(b) train/val/test 三段 `subject_id` 兩兩交集為空集；(c) 若某 class 在 val/test 比例 < 5% 採 stratified sampling 重切（UC-1 EF-3）；(d) leakage 防護單元測試 `tests/unit/test_subject_split_leakage.py` 通過。**不變式檢核**：`CorpusUnificationJob` invariant #1（subject-level split 不可洩漏）必由 `repository.save()` 強制檢查；違反拋 `SubjectLeakageError`。**Knowledge 錨點**：[[L04_LEM_Eval_Pretraining_Feedback_Failure]]。 |
| D3.5 | S3 | 統一張量集（HDF5 / WebDataset）+ manifest | C1 | UC-1 步驟 7–8 / `CorpusUnificationJob` 全 invariants | (a) 單一 HDF5/WebDataset 張量集產出，`n_samples ≥ 1.5e6`；(b) `manifest.json` 含 `corpus_list` / `sample_count` / `sha256` / `split_manifest_uri` 四欄（aggregate invariant #3）；(c) 整體流水線於 ≤ 72 小時內完成（Story 1 Scenario 1）；(d) `partial_corpus_flag` 單調不可清除（aggregate invariant #4）。**驗收**：`CorpusUnificationJob.status = "completed"` 才得進入 S4。 |
| D3.6 | S3 | Channel layout 規範（C1 側） | C1 | Story 3（資料側） | `domain/channel_layout.py::ChannelLayout` 純 dataclass 完成，含 `n_channels ∈ {16, 23, 64, 128}` + `channel_names` + `channel_positions_3d`（optional）+ `channel_mask`。**驗收**：C2 模型側 `channel_as_sentence_adapter` 僅接受本 dataclass，不知 MNE 原生通道物件。**Knowledge 錨點**：[[F23_LEM_Channel_Flexibility]] / [[P124_Channel-as-Sentence_Tokenization]] / [[P116_BIOT]]。 |

### 2.4 S4 — Model Implementation & Pretraining

| # | 階段 | 交付物 | 所屬 BC | 關聯 Story / UC / Aggregate | Definition of Done |
|---|------|--------|---------|----------------------------|---------------------|
| D4.1 | S4 | `SAPLBackboneSpec` Domain dataclass | C2 | UC-2 / `PretrainingRun` invariant #3 | `domain/sapl_backbone_spec.py` 完成，欄位含 `n_layers` / `d_model` / `n_heads` / `attention_kind ∈ {"criss_cross", "vanilla"}` / `rotary_base` / `channel_tokenization`。**驗收**：(a) 純 dataclass 不依賴 torch；(b) 單元測試斷言 `d_model % n_heads == 0`；(c) 可 YAML/JSON 序列化。**Knowledge 錨點**：[[F26_LEM_Backbone_Architecture]] / [[P123_CBraMod]] / [[P124_Channel-as-Sentence_Tokenization]]。 |
| D4.2 | S4 | 三損失純數學定義 | C2 | UC-2 / `PretrainingRun` invariant #5 | `domain/loss_definitions.py` 完成，含 `mask_objective` / `subject_adversarial_objective` / `text_contrastive_objective` / `grl_lambda_schedule`。**驗收**：(a) 純 numpy 實作不依賴 torch；(b) 單元測試斷言 `grl_lambda_schedule(step=5000, warmup_steps=10000, lambda_max=1.0) ∈ [0.4, 0.6]`（UC-8 Scenario 1）；(c) `λ_schedule` 於 `[0, warmup_steps]` 單調非遞減（aggregate invariant #4）。**Knowledge 錨點**：[[F22_LEM_Pretraining_Objective]] / [[P137_MAE]] / [[P144_NeuroLM]] / [[P114_BENDR]]。 |
| D4.3 | S4 | Spatio-Temporal Transformer impl（criss-cross + rotary） | C2 | UC-2 / Story 3 模型側 / `SAPLBackboneSpec` | `infra/torch/sapl_transformer_impl.py` + `criss_cross_attention.py` + `rotary_embedding.py` + `channel_as_sentence_adapter.py` 完成。**驗收**：(a) `SAPLTransformer(spec)` 可前向接受 16/23/64/128 ch 異質 batch（Story 3 Scenario 1）；(b) 通道遺失位置（mask=0）梯度貢獻為 0；(c) 對照組 `4d_physical` PE 切換可行（Story 3 Scenario 2，對照組 embedding 與主方案 cosine < 0.95）；(d) ~150M 參數實測。**Knowledge 錨點**：[[F26]] / [[P123_CBraMod]] / [[P116_BIOT]] / [[P113_4D_Physical_Positional_Encoding]]。 |
| D4.4 | S4 | GRL `torch.autograd.Function` impl + Lightning 排程 callback | C2 | UC-8 / `PretrainingRun` invariant #4 | (a) `infra/torch/gradient_reversal_fn.py::GradientReversalFn` 實作 forward / backward；(b) `usecase/grl_schedule_orchestrator.py` 純邏輯 + `infra/lightning/grl_monitor_callback.py` 配套；(c) UC-8 Scenario 1：step 5000 λ ∈ [0.4, 0.6] 整合測試通過；(d) UC-8 Scenario 2：連續 ≥ 50 step 梯度 norm > 100×（移動平均）或 NaN 觸發 `loss_explosion_detected` 並暫停訓練 + 保存最近合法 checkpoint。**不變式檢核**：`PretrainingRun.status` 由 `running` → `paused_safe` 之轉移為唯一合法 checkpoint 寫入時機（aggregate invariant #2）。**Knowledge 錨點**：[[P144_NeuroLM]]。 |
| D4.5 | S4 | `SAPLPretrainPipeline` Application + Lightning module | C2 | UC-2 / `PretrainingRun` | (a) `usecase/sapl_pretrain_pipeline.py::compute_joint_loss(segment_batch, backbone_spec, λ_value)` 純 Application 邏輯（不繼承框架）；(b) `infra/lightning/sapl_module.py::SAPLLightningModule.training_step` 委派至 Application；(c) 每 step `loss_history[step]` 完整含 `L_mask` / `L_subj_adv` / `L_text_cl` 三欄（aggregate invariant #5）；(d) `loss_history` append-only（aggregate invariant #1）。**驗收**：Step 2 Conflict 3（LightningModule 邊界）解決方案落地。 |
| D4.6 | S4 | UC-2 預訓練主結果運行 + checkpoint | C2 | UC-2 Main Success Flow / `PretrainingRun` invariant #2 | (a) 4×H100 節點上 `pretrain_sapl_eeg --objective all3 --budget 700h` 執行；(b) ≤ 700 H100 小時內完成 ≥ 1 epoch（Story 2 Scenario 1）；(c) 三損失曲線無 NaN / Inf；(d) `checkpoints/sapl_eeg_main/` 含 weights + tokenizer + config；(e) `PretrainingRun.status = "completed"` 且 `checkpoint_uri` 寫入；(f) `hyperparameters` 自 `create` 起 immutable（aggregate invariant #3）。 |
| D4.7 | S4 | UC-6 訓練側：3 組 leave-one-out runs | C2 | UC-6 訓練側 / `AblationStudy` invariants | (a) 3 組消融 runs（移除 L_mask / 移除 L_subj_adv / 移除 L_text_cl）皆完成 OR 標記 `did_not_converge = true`（UC-6 EF-2）；(b) 3 組 + main run 共用同一 `CorpusUnificationJob` ref（aggregate invariant #2）；(c) `strategy` 旗標單調（A_full_retrain 或 B_subset 二選一，一經設定不可改，aggregate invariant #3）；(d) 未收斂 run 不視為「目標可移除」之證據（aggregate invariant #4）。 |
| D4.8 | S4 | Adapter / Repository 實作（C2 側） | C2 | D2.4 / UC-2 / UC-8 | (a) `adapter/hf_tokenizer.py::HFFrozenTextEncoder` 實作 `AbstractTextEncoder.encode(texts) -> np.ndarray`（不外洩 torch tensor，step2 Conflict 5）；(b) `adapter/local_checkpoint_storage.py` 實作 `AbstractCheckpointStorage`（本地 / NFS / S3 三後端）；(c) `adapter/wandb_logger.py` 實作 `AbstractMetricLogger`。**驗收**：Application layer 僅依賴 ABC，不 import 任何具體 adapter 類別（單元測試 `test_application_purity.py` 驗證）。 |

### 2.5 S5 — Fine-tuning, Evaluation & Ablation

| # | 階段 | 交付物 | 所屬 BC | 關聯 Story / UC / Aggregate | Definition of Done |
|---|------|--------|---------|----------------------------|---------------------|
| D5.1 | S5 | 評估指標 Domain 實作 | C3 | Story 5 / 7 / UC-6 評估側 | `domain/metrics.py` 完成：`bleu_1` / `cohen_kappa` / `event_f1` / `bootstrap_ci(n=1000)`。**驗收**：(a) 純 numpy / scipy 不依賴 torch；(b) `bootstrap_ci` 回傳 `(mean, lower, upper)` 三元組；(c) 單元測試含已知答案案例（BLEU-1 vs sacrebleu 參考實作）。**Knowledge 錨點**：[[F25_LEM_Evaluation_Benchmarking]] / [[P118_Brain4FMs]]。 |
| D5.2 | S5 | 跨受試者開放詞彙 BLEU-1 主結果評估 | C3 | Story 5 / `EvaluationRun` invariants | (a) `usecase/eval_open_vocab_pipeline.py` + `scripts/evaluate.py --task open_vocab --metric bleu1` 執行；(b) 在 held-out subject 上微調 + 評估，BLEU-1 較 [[P135_LaBraM]] / [[P144_NeuroLM]] / [[P123_CBraMod]] 三基準之最佳值高 ≥ 4 pp（假說 H1，Story 5 Scenario 1）；(c) 結果含 95% bootstrap CI（n=1000），CI 下界仍高於最佳基準（aggregate invariant #2）；(d) `checkpoint_uri` immutable bound（aggregate invariant #1）。**Knowledge 錨點**：[[F25]] / [[P135_LaBraM]] / [[P144_NeuroLM]] / [[P123_CBraMod]]。 |
| D5.3 | S5 | 基準復現結果 + `reproduced_below_paper` 旗標 | C3 | Story 5 Scenario 2 / `EvaluationRun` invariant #3 | (a) [[P135_LaBraM]] / [[P144_NeuroLM]] / [[P123_CBraMod]] 於本聯集張量集上微調 + 評估；(b) 任一基準較其原論文低 ≥ 3 pp 時，`baseline_results[name].reproduced_below_paper = true`（aggregate invariant #3）；(c) 論文 / 報告措辭採「於本聯集上之復現結果」之保守措辭，不宣稱優於原論文數字；(d) 對該基準原作者已發出聯絡 email（issue tracker 連結寫入 footnote）。 |
| D5.4 | S5 | UC-6 評估側：消融對照表 + bootstrap CI | C3 | UC-6 評估側 / `AblationStudy` 完整性 | (a) 對照表含 4 列（full / no-mask / no-adv / no-cl）× 多評估指標；(b) 每列含 95% bootstrap CI（n=1000，Story 6 Scenario 1）；(c) Scenario 2：移除 L_subj_adv 之版本之跨受試者 BLEU-1 下降 ≥ 2 pp；(d) `AblationStudy.status = "completed"` 之前必三組 leave_out 皆有 run_ref（aggregate invariant #1）。 |
| D5.5 | S5 | BCI-IV-2a + TUH 泛化結果（Brain4FMs 切分相容） | C3 | Story 7 / `EvaluationRun` invariant #4 / `BenchmarkSplit` | (a) `usecase/eval_brain4fms.py` + `adapter/brain4fms_split_reader.py` 完成；(b) 結果 JSON 含 `cohen_kappa`（BCI-IV-2a）+ `event_f1`（TUH）；(c) `subject_id` 與 [[P118_Brain4FMs]] 2026 切分 100% 對應（Story 7 Scenario 1，aggregate invariant #4）；(d) Scenario 2：BCI-IV-2a Cohen's κ 較最佳 LEM 基線高 ≥ 2 pp（次要目標）。**Knowledge 錨點**：[[P118_Brain4FMs]] / [[F25_LEM_Evaluation_Benchmarking]]。 |

### 2.6 S6 — Release & Deployment

| # | 階段 | 交付物 | 所屬 BC | 關聯 Story / UC / Aggregate | Definition of Done |
|---|------|--------|---------|----------------------------|---------------------|
| D6.1 | S6 | HuggingFace Hub 三檔發佈 | C3 | Story 4 Scenario 1 / `ReleasedCheckpoint` | (a) `usecase/release_checkpoint.py` + `adapter/hf_hub_uploader.py` 完成；(b) repo 含 `pytorch_model.bin`（或 safetensors）+ `config.json` + `fine_tune_example.py` 三檔；(c) README 含 SHA256 hash + 訓練 H100 小時數 + 預訓練語料清單 + 授權聲明；(d) `pre-release` 通過 Story 5 主結果驗證才得 publish（依賴 D5.2）。**Knowledge 錨點**：[[F24_LEM_Post_Pretraining_Deployment]]。 |
| D6.2 | S6 | 第三方一鍵載入煙霧測試 | C3 / X | Story 4 Scenario 2 | (a) CI job 模擬第三方執行 `from_pretrained("sapl-eeg/main")`；(b) 1 step fine-tune 無錯誤完成；(c) 載入時間 ≤ 5 分鐘（含下載）；(d) fine-tune step 不需修改骨幹原始碼。**驗收**：CI 之 `release_smoke_test.yml` 通過。 |
| D6.3 | S6 | 評估結果 LaTeX 表格 + 圖表 export | C3 | D5.2 / D5.4 / D5.5 | (a) 主結果表（SAPL-EEG vs 3 基線 BLEU-1）匯出為 `tables/main_result.tex`；(b) 消融表（4 列 × 多指標 + CI）匯出為 `tables/ablation.tex`；(c) Brain4FMs 兼容結果匯出為 `tables/brain4fms.tex`；(d) 所有表格 caption 含 N、bootstrap n、95% CI 標示。 |

### 2.7 S7 — Writing, Submission & Maintenance

| # | 階段 | 交付物 | 所屬 BC | 關聯 Story / UC / Aggregate | Definition of Done |
|---|------|--------|---------|----------------------------|---------------------|
| D7.1 | S7 | NeurIPS / ICLR / Nature MI 投稿稿 v1 | X | 假說 H1 / 全 stories | (a) 含 Introduction（錨定 [[F22]] / [[L04]]）+ Related Work（含 [[P135_LaBraM]] / [[P144_NeuroLM]] / [[P123_CBraMod]] / [[P137_MAE]] / [[P114_BENDR]] 等）+ Method + Experiments + Discussion + Limitations；(b) Limitations 段明確列示「基準復現低於原論文」之保守措辭（D5.3）；(c) 所有量化結果 trace 至 `EvaluationRun.eval_id`；(d) 引用之 BibTeX 與 Knowledge 卡片之 source 一致。 |
| D7.2 | S7 | 補件回應材料（rebuttal） | X | — | (a) 額外消融 / 補做實驗於 `experiments/rebuttal/` 隔離；(b) 不變更已 publish 之 main `Checkpoint`（aggregate immutability）；(c) 新 `EvaluationRun` 開新 eval_id（aggregate invariant #1）。 |
| D7.3 | S7 | 預訓練配方 corpus contribution 釋出 | C1 | Story 1 副產物 / [[F20]] | (a) phoneme-onset annotation 釋出（subject 完成 IRB / 匿名後）；(b) `split_manifest.json` 釋出供社群復現；(c) 6 語料 license 合規檢核完成。 |
| D7.4 | S7 | DDD Evolution trigger 重檢 + Step 3 升級判斷 | X | `step3_ddd_model.md` §Phase F | 於三時點各執行一次重檢（Sprint 規劃啟動 / 主結果完成 / 論文 ready），結果存於 `_evolution_scan_*.md`：(a) T2.1 async 跨 context 是否觸發；(b) T2.5 evaluation API 對外開放是否觸發；(c) 若任一觸發 → 重跑 Step 3 升級至 L2 並補上 Domain Events / ACL / Context Map。 |

---

## 3. Aggregate Invariant × DoD 反向追蹤表

> 確認 Step 3 之 17 條 aggregate invariants 皆於本矩陣至少一條 DoD 被強制檢核：

| Aggregate | Invariant 編號 | 內容（節錄） | 強制檢核之 DoD |
|---|---|---|---|
| `CorpusUnificationJob` | #1 | subject-level split 不可洩漏 | D3.4（leakage 單元測試 + repository.save 拋異常） |
| `CorpusUnificationJob` | #2 | `sampling_rate == 256` 統一 | D3.2 |
| `CorpusUnificationJob` | #3 | manifest 含 4 欄完整性 | D3.5 |
| `CorpusUnificationJob` | #4 | `partial_corpus` 單調 | D3.1, D3.5 |
| `PretrainingRun` | #1 | loss_history append-only | D4.5 |
| `PretrainingRun` | #2 | checkpoint 寫入時機限 `completed` / `paused_safe` | D4.4, D4.6 |
| `PretrainingRun` | #3 | hyperparameters immutable | D4.1, D4.6 |
| `PretrainingRun` | #4 | GRL warmup 單調非遞減 | D4.2 |
| `PretrainingRun` | #5 | 三損失各 step 完整記錄 | D4.5 |
| `AblationStudy` | #1 | leave-one-out 三組完整 | D4.7, D5.4 |
| `AblationStudy` | #2 | 共用 `CorpusUnificationJob` ref | D4.7 |
| `AblationStudy` | #3 | `strategy` 旗標單調 | D4.7 |
| `AblationStudy` | #4 | 未收斂 run 不視為「可移除」證據 | D4.7 |
| `EvaluationRun` | #1 | `checkpoint_uri` immutable | D5.2, D5.5 |
| `EvaluationRun` | #2 | bootstrap CI n=1000 必伴隨 | D5.2, D5.4 |
| `EvaluationRun` | #3 | `reproduced_below_paper` 旗標 | D5.3 |
| `EvaluationRun` | #4 | Brain4FMs 切分 100% 對應 | D5.5 |

✅ **17 / 17 條 invariant 皆有對應 DoD 強制檢核點**。

---

## 4. Bounded Context × SDLC 階段分佈統計

| BC | S1 | S2 | S3 | S4 | S5 | S6 | S7 | 合計 |
|---|---|---|---|---|---|---|---|---|
| **C1**（Pretraining Data Engineering） | — | — | 6 | — | — | — | 1 | 7 |
| **C2**（Foundation Model Training） | — | — | — | 8 | — | — | — | 8 |
| **C3**（Evaluation & Deployment） | — | — | — | — | 5 | 3 | — | 8 |
| **X**（Cross-context / Infra） | 5 | 5 | — | — | — | — | 3 | 13 |
| **合計** | 5 | 5 | 6 | 8 | 5 | 3 | 4 | **36 交付物** |

**觀察**：
- S1–S2 之交付物多為 cross-context（架構 / 領域模型 / 詞彙表本身就是 cross-cutting）；
- S3 全部歸 C1；S4 全部歸 C2；S5 全部歸 C3 — 三 BC 在 SDLC 中呈**順序串接（同步單向流程）**，符合 Step 3 §Phase E 之「採同步流程、ID-only 跨 aggregate 引用」設計；
- 若未來 T2.1 觸發（async 跨 context），S5 與 C2 之 D4.6 將出現重疊（事件驅動），屆時本矩陣需重做。

---

## 5. Story / UC 與交付物對應追蹤表

| Story / UC | 主要對應 DoD | 次要對應 DoD |
|---|---|---|
| Story 1 / UC-1 | D3.1–D3.5 | D2.3, D3.6 |
| Story 2 / UC-2 | D4.1, D4.3, D4.5, D4.6 | D4.2, D4.8 |
| Story 3 | D3.6（資料側）, D4.3（模型側） | D4.1 |
| Story 4 | D6.1, D6.2 | D5.2（前置） |
| Story 5 | D5.1, D5.2, D5.3 | D6.3 |
| Story 6 / UC-6 | D4.7（訓練側）, D5.4（評估側） | D5.1 |
| Story 7 | D5.5 | D5.1, D6.3 |
| Story 8 / UC-8 | D4.2, D4.4 | D4.6 |

✅ **8 / 8 stories + 4 / 4 use cases 皆有 ≥1 個主要對應 DoD**。

---

## 6. 風險 × DoD 反向追蹤表

依 `step0_three_dim_decomposition.md` §三 + step8 hypothesis spec 之 R1–R4 風險：

| 風險 | 緩解之 DoD | 不變式 / 監控 |
|---|---|---|
| **R1 — GRL 對抗損失訓練不穩定** | D4.2（λ_schedule 純函式驗證）, D4.4（爆炸偵測 callback） | `PretrainingRun` invariants #2/#4；UC-8 Scenario 2 自動暫停 |
| **R2 — 部分語料缺音素級標註** | D3.3（low_align_conf 旗標 + AF-1 / EF-2） | `phoneme_onsets` coverage ≥ 90%；無語音之語料標 `absent` |
| **R3 — 預訓練 H100 預算嚴格上限** | D4.6（≤ 700 H100h 強制）, D4.7（消融 strategy 旗標單調） | `AblationStudy` invariant #3；無 hyperparameter sweep 空間 |
| **R4 — 基準復現可能不達原論文數字** | D5.3（`reproduced_below_paper` 旗標 + 論文措辭保守） | `EvaluationRun` invariant #3 |

✅ **4 / 4 風險皆有對應 DoD 緩解**。

---

## 7. CP4 — Step 4 自我掃描（L1 錨定）

| 檢核項 | 結果 |
|---|---|
| 矩陣是否覆蓋 SDLC 七階段？ | ✅ S1–S7 各 ≥3 個交付物 |
| 每個 DoD 是否引用 Knowledge `[[CARD_ID]]` 或上游 artifact？ | ✅ 36 / 36 交付物達標 |
| 17 條 aggregate invariants 是否皆有強制檢核 DoD？ | ✅ 17 / 17（§3 反向追蹤表） |
| 8 stories + 4 UCs 是否皆有對應 DoD？ | ✅ 12 / 12（§5 對應表） |
| 4 個 R 風險是否皆有緩解 DoD？ | ✅ 4 / 4（§6 反向追蹤表） |
| 3 個 Bounded Contexts 是否皆有交付物？ | ✅ C1=7, C2=8, C3=8, X=13 |
| 是否與 Step 3 之 L1 級別一致（無 Domain Event / ACL 之 DoD）？ | ✅ 一致；ACL / Domain Event 暫不入矩陣，依 Phase F 觸發後再補（D7.4） |
| 是否含實作程式碼？ | ✅ 否（Rule 1 遵守） |
| 輸出語言？ | ✅ 繁體中文（Rule 6） |

**結論**：本 Step 4 通過 L1 錨定自我掃描，無 L1-missing 論述。

---

## 8. Session 狀態更新

`step0_implement_session.json` 建議下次更新欄位：
- `current_step: 4`
- `step4_sdlc_stage_count: 7`
- `step4_deliverable_count: 36`
- `step4_dod_invariant_coverage: "17/17"`
- `step4_story_coverage: "8/8"`
- `step4_uc_coverage: "4/4"`
- `step4_risk_coverage: "4/4"`
- `step4_bc_distribution: {"C1": 7, "C2": 8, "C3": 8, "X": 13}`
- `step4_completed_at: "2026-05-24T..."`

---

## 9. 交叉引用

- 上游 Step 3：`step3_ddd_model.md` §Phase B/C/D/F（BC / Aggregate / Ubiquitous Language / Evolution Triggers）
- 上游 Step 2：`step2_architecture_layers.md` §Phase B/C（Onion 4 層 + 42 modules）
- 上游 Step 1：`step1_user_stories.md`（8 stories）+ `step1_use_cases.md`（UC-1/2/6/8）
- 上游 Step 0：`step0_three_dim_decomposition.md` §三（工程過程維度與 R1–R4 風險）+ `step0_knowledge_anchors.md`
- 下游 Step 5（DevOps / CI/CD）：將以本 Step 4 之 36 個 DoD 為依據設計 pipeline 階段、自動化測試門檻、監控告警規則；特別注意 D3.4（leakage 單元測試）、D4.4（爆炸偵測 callback）、D5.2 / D5.4（bootstrap CI 自動產生）三類關鍵 gate
- 下游 Step 6（Sprint Plan）：將以本 Step 4 之 BC 分佈（§4）+ Story/UC 對應（§5）為依據規劃 sprint 流；S3→S4→S5 之順序串接已寫入 Step 0 §三之 critical path

→ 種子修正紀錄：將追加至 `_seed_corrections.md` § Step 4 段落（如有 Step 0 之 process seed 衝突，需 cross-check）。
→ 自我掃描追加：`_unsupported_claims.md` § Step 4 段落（本步驟結論：無 L1-missing 論述）。
