# Step 3 — DDD 領域驅動設計模型（SAPL-EEG）

> **上游來源**：`step1_user_stories.md`（8 stories）+ `step1_use_cases.md`（4 UCs）+ `step2_architecture_layers.md`（Onion 4 層 + 42 modules）+ `step2_framework_survey.md`（PyTorch Lightning + HuggingFace transformers + MNE-Python + Braindecode）
> **Knowledge 鎖定**：`step0_knowledge_anchors.md` 35 張卡片
> **日期**：2026-05-24
> **產出語言**：繁體中文（Rule 6）
> **規則底線**：本步驟僅產出設計規約，**不產出任何程式碼**（Rule 1）

---

## Phase A — 推薦演化級別（Recommended Evolution Level）

### 決策依據

| 訊號 | 觀察值 | 對應規則 |
|------|--------|----------|
| User Story 數 | 8（`step1_user_stories.md`） | `references/ddd_evolution_levels.md` |
| 升級為 UC 之 Story 數 | 4（UC-1 / UC-2 / UC-6 / UC-8） | 高度不確定 / epic-scale 工作 |
| 總可排程單元數 | 8 + 4 = 12 | L1 區間（6–15） |
| Knowledge 卡片覆蓋面 | 35 張，跨 Plane F20 / F22 / F23 / F24 / F25 / F26 六個面 | 多子領域（multi-subdomain） |
| 專案壽命 | 12 個月（含資料工程 2m + 預訓練 4m + 評估 3m + 寫作 3m） | T1.5 觸發 |
| 團隊規模 | 主團隊 + ML infra 協作者 + H100 cluster 管理者 ≥ 3 人 | T1.4 觸發 |
| Primary framework | PyTorch Lightning + HuggingFace transformers | 框架社群已成熟之分層字彙 |

### 演化觸發訊號掃描（依 `references/evolution_triggers.md`）

**L0 → L1 觸發**（皆已觸發，故 L0 不再適用）：

- ✅ **T1.4（團隊規模 ≥ 3）**：研究主團隊 + H100 cluster 管理者 + ML infra 工程協作者，明確跨 3 個 actor 角色（見 UC-2 §Stakeholders & UC-8 §Stakeholders）
- ✅ **T1.5（專案壽命 ≥ 6 個月）**：12 個月 SDLC 已寫入 `step0_three_dim_decomposition.md` §三，超過 6 個月閾值兩倍
- ✅ **T1.3（測試脆性 / 缺失不變式風險）**：subject-level split 防洩漏屬「不應發生之狀態」之 invariant；UC-1 §EF-3 與 step8 §Risk R1 皆已預示，若無聚合根強制執行則 production 易出現 leakage bug

**L1 → L2 觸發**（檢核未滿足，故 L2 暫不需要）：

- ✗ **T2.1（async 跨 context 通訊）**：目前 Pretraining → Evaluation 採同步流程（產出 checkpoint → 微調 → 評估），非 async event-driven；單一 H100 cluster 工作流，沒有需要訂閱模式之多消費者
- ✗ **T2.2（legacy 整合 + 語彙衝突）**：HuggingFace Hub / MNE-Python / Brain4FMs 切分檔皆屬「現代社群 SDK」非 legacy 系統；唯一 ACL 候選為 Whisper-Forced-Aligner，但其輸出語彙（音素 + onset_time）與 Domain `PhonemeOnset` 直接對應，無需重大反腐
- ✗ **T2.3（Strangler Fig）**：本專案為從零開始建構，不涉及替換既有系統
- ✗ **T2.4（多團隊獨立 release）**：單一主團隊負責所有 context，無獨立 release cycle
- ✗ **T2.5（分散式 / 微服務邊界）**：交付物為「單一 HuggingFace Hub repo + 一份論文」，非 microservice deployment

### 推薦結論

> **本步驟推薦級別：L1 — Standard**
>
> 12 個可排程單元、多子領域（6 個 Plane）、12 個月壽命、跨 3 角色協作 → 完整落在 L1 範圍。L2 之 Domain Events / ACL / Context Map 對本研究專案為 over-engineering（單向同步工作流即可），延後至 future trigger 觸發再行升級。

CP3 時使用者可覆蓋此推薦；本檔將於 Phase F 列出「何時應升級至 L2」之具體觸發訊號。

---

## Phase B — Bounded Contexts（界限上下文）

依 `references/bounded_context_design_rules.md` 雙啟發法（Story Grouping × Onion-Layer Cohesion）交叉檢核，本系統劃為 **3 個 Bounded Context**：

### 1. Pretraining Data Engineering Context（預訓練資料工程上下文）

**對應 User Stories / UCs**：
- UC-1（Story 1）— 統一 6 語料為 SAPL-EEG 預訓練張量集
- Story 3 — 通道彈性 adapter 處理 16/23/64/128 ch 異質性（資料側部分；模型側部分歸 Context 2）

**對應 Onion Modules**（來自 `step2_architecture_layers.md`）：
- Domain：`domain/eeg_segment.py`、`domain/channel_layout.py`、`domain/phoneme_onset.py`、`domain/subject_split_rule.py`、`domain/phoneme_alignment_rule.py`
- Application：`usecase/abstract_loader.py`（`AbstractRawCorpusLoader` / `AbstractForcedAligner`）、`usecase/corpus_unify_pipeline.py`
- Adapter：`adapter/mne_raw_loader.py`、`adapter/mne_ica_wrapper.py`、`adapter/whisper_aligner_client.py`、`adapter/webdataset_streamer.py`
- Framework：`infra/lightning/sapl_datamodule.py`

**Knowledge 錨點**（L1 必要）：
- [[F20_LEM_Pretraining_Data_Engineering]] — 多源資料配比 × 規模 × ablation 缺席之核心問題
- [[F23_LEM_Channel_Flexibility]] — 通道異質性 setup-agnostic 處理
- [[L04_LEM_Eval_Pretraining_Feedback_Failure]] — subject-level split 防洩漏（修補回饋 #1 之資料側責任）
- [[P124_Channel-as-Sentence_Tokenization]] / [[P116_BIOT]] — 通道彈性事實標準
- [[P152_TUEG]] — 6 語料聯集之核心來源

**邊界理由（繁中，~80 字）**：
此 context 負責「raw 訊號 → 規範化張量集」之全部語彙：`EEGSegment` / `ChannelLayout` / `PhonemeOnset` / `subject_id` / `corpus_id` / `low_align_conf`。其與下游模型側之邊界明確劃在「Adapter 將 MNE `Raw` 轉為純 `EEGSegment` dataclass 之出口」（Conflict 4 in step2），下游 context 不再操作 MNE / Whisper 物件，僅消費純 dataclass。subject-level split 規則屬本 context 強不變式（避免下游 context 誤碰）。

---

### 2. Foundation Model Training Context（基礎模型訓練上下文）

**對應 User Stories / UCs**：
- UC-2（Story 2）— 三目標聯合預訓練 SAPL-EEG ~150M 骨幹
- UC-8（Story 8）— GRL 對抗損失排程穩定化與監控告警
- UC-6（Story 6）— 三目標 vs 留一目標消融證據產出（**訓練側部分**；其評估側部分歸 Context 3）
- Story 3 — 通道彈性 adapter 處理 16/23/64/128 ch 異質性（**模型側部分**；資料側部分歸 Context 1）

**對應 Onion Modules**：
- Domain：`domain/sapl_backbone_spec.py`、`domain/loss_definitions.py`
- Application：`usecase/sapl_pretrain_pipeline.py`、`usecase/grl_schedule_orchestrator.py`、`usecase/ablation_leave_one_out.py`、`usecase/abstract_text_encoder.py`、`usecase/abstract_storage.py`（部分）
- Adapter：`adapter/hf_tokenizer.py`、`adapter/local_checkpoint_storage.py`、`adapter/wandb_logger.py`
- Framework：`infra/torch/sapl_transformer_impl.py`、`infra/torch/criss_cross_attention.py`、`infra/torch/rotary_embedding.py`、`infra/torch/channel_as_sentence_adapter.py`、`infra/torch/four_d_physical_pe.py`、`infra/torch/gradient_reversal_fn.py`、`infra/lightning/sapl_module.py`、`infra/lightning/grl_monitor_callback.py`、`infra/lightning/checkpoint_callback.py`

**Knowledge 錨點**（L1 必要）：
- [[F22_LEM_Pretraining_Objective]] — 三目標聯合預訓練 Plane C
- [[F26_LEM_Backbone_Architecture]] — Spatio-Temporal Transformer 骨幹
- [[P123_CBraMod]] — criss-cross attention 譜系
- [[P135_LaBraM]] — 主要對照基準（VQ + Masked-Token）
- [[P144_NeuroLM]] — GRL 對抗損失設計來源 + 不穩定先例
- [[P137_MAE]] — 音素起始感知遮罩之譜系
- [[P114_BENDR]] — 對比預測編碼譜系
- [[P126_CoMET]] — Hybrid 對比 + 遮罩混合之先例

**邊界理由（繁中，~80 字）**：
此 context 之核心語彙為「訓練 run 之生命週期」：`SAPLBackboneSpec` / `PretrainingRun` / `LossWeightSchedule` / `GRLSchedule` / `TrainingLoss` / `Checkpoint`。其消費 Context 1 之 `EEGSegment` 但不知其原始來源語料（loose coupling）；其產出 `Checkpoint` 但不知 Context 3 將如何評估之（產出物導向）。UC-8（GRL 排程）內聚於本 context 因其唯一服務對象為訓練 run；UC-6 消融之 3 組 leave-one-out **訓練**屬本 context，**評估比對**屬 Context 3。

---

### 3. Evaluation & Deployment Context（評估與部署上下文）

**對應 User Stories / UCs**：
- Story 4 — 發佈可微調之 SAPL-EEG 檢查點
- Story 5 — 跨受試者開放詞彙 BLEU-1 主結果評估
- Story 7 — BCI-IV-2a / TUH 泛化結果與 Brain4FMs 切分相容
- UC-6（Story 6）— 三目標 vs 留一目標消融證據產出（**評估側部分**；訓練側歸 Context 2）

**對應 Onion Modules**：
- Domain：`domain/metrics.py`（`bleu_1` / `cohen_kappa` / `event_f1` / `bootstrap_ci`）
- Application：`usecase/eval_open_vocab_pipeline.py`、`usecase/eval_brain4fms.py`、`usecase/release_checkpoint.py`、`usecase/abstract_storage.py`（部分）
- Adapter：`adapter/brain4fms_split_reader.py`、`adapter/braindecode_baseline_loader.py`、`adapter/hf_hub_uploader.py`
- Framework：`scripts/evaluate.py`、`scripts/ablation.py`（評估端）、`scripts/release.py`

**Knowledge 錨點**（L1 必要）：
- [[F24_LEM_Post_Pretraining_Deployment]] — setup-agnostic 部署目標
- [[F25_LEM_Evaluation_Benchmarking]] — BLEU / Cohen's κ / Brain4FMs 切分評估規範
- [[P118_Brain4FMs]] — 2026 標準切分基準
- [[P135_LaBraM]] / [[P123_CBraMod]] / [[P144_NeuroLM]] — 三基準復現對照

**邊界理由（繁中，~80 字）**：
此 context 之核心語彙為「checkpoint 變成可比較之科學證據」：`EvaluationRun` / `BenchmarkResult` / `BLEU1Score` / `CohenKappa` / `EventF1` / `BootstrapCI` / `BaselineComparison` / `ReleasedCheckpoint`。其消費 Context 2 之 `Checkpoint` 並比對 [[P135_LaBraM]] / [[P123_CBraMod]] / [[P144_NeuroLM]] 之復現結果，產出論文表格與 HuggingFace Hub repo。與 Context 2 之邊界劃在「checkpoint URI / SHA256」這個值物件；本 context 不知 GRL λ 排程細節（only ingests final weights）。

---

### Phase B 衝突點處置記錄

| 衝突 | 啟發法 1（Story Grouping）建議 | 啟發法 2（Onion Cohesion）建議 | 解決 |
|------|--------------------------------|--------------------------------|------|
| Story 3 通道 adapter | 與資料統一（UC-1）同 context | 與骨幹模型實作（UC-2）同 context | **拆兩半**：channel_layout 規範屬 Context 1；channel_as_sentence_adapter / four_d_physical_pe impl 屬 Context 2 |
| UC-6 消融 | 與訓練（UC-2）同 context | 與評估（Story 5）同 context | **拆兩半**：3 組 leave-one-out **訓練** 屬 Context 2；對照表 + bootstrap CI + 視覺化屬 Context 3 |
| `Checkpoint` 概念 | 出現在 UC-2 產出與 Story 4/5/7 輸入 | Domain 層無對應 module，僅 Application 層之 `AbstractCheckpointStorage` | **採跨 context Value Object**：以「checkpoint URI + SHA256」為兩 context 之共享值物件介面；Context 2 寫入，Context 3 唯讀（無共用可變狀態，符合 L1 規範） |

---

## Phase C — Aggregate Roots（聚合根）與 Repository 介面

依 `references/aggregate_design_rules.md`，為三個 Bounded Context 各設計 Aggregate Root，總計 **4 個聚合根**。

---

### Aggregate Root 1：`CorpusUnificationJob`（Pretraining Data Engineering Context）

**核心不變式（Invariants）**：
1. **subject-level split 不可洩漏**：`train_subjects ∩ val_subjects ∩ test_subjects = ∅`（任意兩兩交集為空集），此不變式於 `save()` 時強制檢查並違反時拋 `SubjectLeakageError`
2. **sampling_rate 統一**：job 之最終張量集中所有 `EEGSegment.sampling_rate == 256`（規範化後）
3. **manifest 完整性**：`manifest.json` 必含 `corpus_list`、`sample_count`、`sha256`、`split_manifest_uri` 四欄；缺一即 job 不可標記為 `completed`
4. **partial_corpus 旗標單調**：一旦 `partial_corpus = true`（EF-1 觸發），不可由後續操作清除（只能新建 job v2）

**內含 Entities**：
- `CorpusUnificationJob`（**root**，含 `job_id`、`status`、`corpus_list`、`manifest_uri`、`partial_corpus_flag`）
- `EEGSegment`（內含 entity，append-only 加入 job）
- `SubjectSplit`（內含 value object：`train_subjects` / `val_subjects` / `test_subjects` 三個 frozenset）
- `PhonemeOnset`（內含 value object，附屬於 `EEGSegment`）

**Repository ABC 介面（屬 Application Layer，符合 step2 之 ABC 設計）**：
- `get_by_id(job_id: str) -> CorpusUnificationJob | None`
- `save(job: CorpusUnificationJob) -> None`（save 時強制檢查 invariants 1–4）
- `list_completed() -> list[CorpusUnificationJob]`

**Knowledge 錨點**：[[F20_LEM_Pretraining_Data_Engineering]]、[[L04_LEM_Eval_Pretraining_Feedback_Failure]]、[[P152_TUEG]]

**設計理由（繁中，~80 字）**：
subject-level split leakage 是 [[L04]] 所述「跨受試者塌陷至 0.11 標準化準確率」回饋失敗模式之 #1 起源。將「split 不可洩漏」上升為 root invariant、由 `save()` 強制檢查，可在「儲存 / publish 給下游 context」這一刻把問題擋住。partial_corpus 單調性確保 EF-1（語料下載失敗）一旦發生，下游 context 拿到的 job 必能誠實報告其侷限。

---

### Aggregate Root 2：`PretrainingRun`（Foundation Model Training Context）

**核心不變式（Invariants）**：
1. **loss history append-only**：`loss_history` 一旦寫入不可竄改過去 step（無時光旅行）
2. **checkpoint_uri 寫入時機**：僅當 `status == "completed"` OR `status == "paused_safe"`（爆炸偵測後優雅停止）時可寫入；`failed` / `running` 狀態下不可寫
3. **hyperparameters immutable post-creation**：`backbone_spec` / `loss_weights_initial` / `grl_schedule_config` 於 `create` 時刻起 immutable；中途調整須開新 run
4. **GRL warmup 一致性**：若 `grl_schedule_config.warmup_steps > 0`，則 `loss_history[0..warmup_steps].lambda_value` 必須單調非遞減
5. **三損失各記錄完整**：每個 step 之 `loss_history[step]` 必含 `L_mask` / `L_subj_adv` / `L_text_cl` 三欄；缺一視為記錄損毀，違反 [[L04]] 之回饋線完整性

**內含 Entities**：
- `PretrainingRun`（**root**，含 `run_id`、`status` ∈ {`created`, `running`, `paused_safe`, `completed`, `failed`}、`backbone_spec`、`corpus_unification_ref`、`checkpoint_uri`）
- `LossHistoryEntry`（內含 entity，append-only：`step`、`L_mask`、`L_subj_adv`、`L_text_cl`、`lambda_value`、`gradient_norm`、`cosine_similarity_pairs`）
- `GRLScheduleConfig`（內含 value object：`warmup_steps`、`lambda_max`、`curve_kind` ∈ {`linear`, `cosine`}）
- `LossWeights`（內含 value object：`lambda_t`（GRL 權重 schedule function ref）、`mu`（L_text_cl 權重））

**Repository ABC 介面**：
- `get_by_id(run_id: str) -> PretrainingRun | None`
- `save(run: PretrainingRun) -> None`（save 時檢查 invariants 1–5）
- `list_active() -> list[PretrainingRun]`（status ∈ {`running`, `paused_safe`}）
- `list_completed_with_checkpoint() -> list[PretrainingRun]`（供下游 Context 3 之 Repository 跨界查詢使用）

**Knowledge 錨點**：[[F22_LEM_Pretraining_Objective]]、[[F26_LEM_Backbone_Architecture]]、[[P144_NeuroLM]]（GRL 設計與不穩定先例）、[[P123_CBraMod]]、[[L04_LEM_Eval_Pretraining_Feedback_Failure]]

**設計理由（繁中，~80 字）**：
這個聚合鎖定「單一預訓練 run 之內部一致性」。UC-8 之爆炸偵測（自動暫停並保存 checkpoint）與 invariant 2 直接對應：唯有 `paused_safe` 狀態下 checkpoint 可寫，確保下游 Context 3 取得之 checkpoint 對應已知合法之 loss 狀態。invariant 5（三損失完整記錄）來自 [[L04]]「F→C 回饋線斷裂」之領域元缺陷：消融分析（UC-6）唯有當每個 step 三損失完整可追溯時才可比較。

---

### Aggregate Root 3：`AblationStudy`（Foundation Model Training Context，第二個聚合根）

**核心不變式（Invariants）**：
1. **leave-one-out 完整性**：一個 `AblationStudy` 必含「移除 L_mask」、「移除 L_subj_adv」、「移除 L_text_cl」三組 `PretrainingRun` 引用；缺一不可標記 `completed`
2. **共用 corpus_unification_ref**：3 組消融 run 與 full main run 必引用同一個 `CorpusUnificationJob`（避免「資料差異污染消融結論」）
3. **strategy 旗標單調**：`ablation_subset_ratio`（策略 B 之子集比例）一旦設定不可中途調整
4. **未收斂 run 不視為「目標可移除」**：若某 leave-one-out run 之 `did_not_converge = true`，該行不可作為「該目標可移除」之證據；只能標記為「待後續穩定化研究」（呼應 UC-6 §EF-2）

**內含 Entities**：
- `AblationStudy`（**root**，含 `study_id`、`main_run_ref`、`leave_out_run_refs: dict[str, run_id]`、`strategy` ∈ {`A_full_retrain`, `B_subset`}、`ablation_subset_ratio`、`status`）
- `AblationStudy` 透過 `run_refs` 引用其他 aggregate（`PretrainingRun`）但不擁有；跨 aggregate 引用採 ID-only

**Repository ABC 介面**：
- `get_by_id(study_id: str) -> AblationStudy | None`
- `save(study: AblationStudy) -> None`（save 時檢查 invariants 1–4）

**Knowledge 錨點**：[[F22_LEM_Pretraining_Objective]]（五範式分化「三目標各自貢獻」之未答方法學問題）、[[L04_LEM_Eval_Pretraining_Feedback_Failure]]

**設計理由（繁中，~80 字）**：
消融研究自成 aggregate 而非附屬於 `PretrainingRun`，因其消費「多個」`PretrainingRun` 並構成跨 run 比較之獨立一致性單元。invariant 2（共用 corpus_unification_ref）是消融嚴謹性之關鍵：若 3 組消融用不同資料切分，消融結論將無法歸因於目標而非資料。

---

### Aggregate Root 4：`EvaluationRun`（Evaluation & Deployment Context）

**核心不變式（Invariants）**：
1. **checkpoint_uri immutable**：一個 `EvaluationRun` 一旦關聯某 checkpoint 後不可換綁；換 checkpoint 須開新 run（保證評估結果與 checkpoint 對應關係之科學完整性）
2. **bootstrap CI n=1000**：所有主指標皆須伴隨 `bootstrap_ci_n1000_lower` / `bootstrap_ci_n1000_upper`（呼應 UC-1 Story 5 §Scenario 1 之要求）；缺 CI 之指標不可標記為「主結果」
3. **baseline 復現旗標**：若某 baseline 復現結果與其原論文差距 ≥ 3 pp（Scenario 2），`baseline_results[name].reproduced_below_paper = true` 必置；論文措辭採保守
4. **Brain4FMs 切分對應**：若 `task ∈ {bci_iv_2a, tuh}`，subject_id 必 100% 對應 [[P118_Brain4FMs]] 2026 切分（Story 7 Scenario 1 之 assertion）

**內含 Entities**：
- `EvaluationRun`（**root**，含 `eval_id`、`checkpoint_ref`、`task` ∈ {`open_vocab_bleu1`, `bci_iv_2a`, `tuh_event_detect`}、`primary_metric`、`bootstrap_ci_lower`、`bootstrap_ci_upper`、`status`）
- `BaselineComparison`（內含 entity：`baseline_name` ∈ {`LaBraM`, `CBraMod`, `NeuroLM`, `BENDR`}、`reproduced_metric`、`paper_metric`、`reproduced_below_paper`、`gap_pp`）
- `BenchmarkSplit`（內含 value object：`subject_id_list`、`split_source` ∈ {`brain4fms_2026`, `internal_held_out`}）

**Repository ABC 介面**：
- `get_by_id(eval_id: str) -> EvaluationRun | None`
- `save(run: EvaluationRun) -> None`（save 時檢查 invariants 1–4）
- `list_by_checkpoint(checkpoint_uri: str) -> list[EvaluationRun]`（追溯一個 checkpoint 被評估過之歷史）

**Knowledge 錨點**：[[F25_LEM_Evaluation_Benchmarking]]、[[F24_LEM_Post_Pretraining_Deployment]]、[[P118_Brain4FMs]]、[[P135_LaBraM]]、[[P123_CBraMod]]、[[P144_NeuroLM]]

**設計理由（繁中，~80 字）**：
評估科學完整性之底線是「checkpoint 與其評估結果之對應關係不可竄改」。invariant 1（checkpoint_uri immutable）直接服務此底線。invariant 3（baseline 復現旗標）來自 step8 §Risk「基準復現可能未達原論文數字」之預先納入：將此旗標上升為 aggregate invariant，可在「論文寫作」流程中強制論文措辭採保守，避免不自覺誇大。

---

### Aggregate 設計總結

| Aggregate Root | Bounded Context | Knowledge 錨點數 | 核心 invariant 數 |
|----------------|------------------|------------------|-------------------|
| `CorpusUnificationJob` | Pretraining Data Engineering | 3 | 4 |
| `PretrainingRun` | Foundation Model Training | 5 | 5 |
| `AblationStudy` | Foundation Model Training | 2 | 4 |
| `EvaluationRun` | Evaluation & Deployment | 6 | 4 |
| **合計 4 聚合根** | 3 contexts | — | 17 invariants |

跨 aggregate 之引用一律採 **ID-only**（如 `AblationStudy.main_run_ref: str = "run_xxx"`），避免直接內含其他 aggregate 之 entity 物件——此為 Vernon Ch. 10 之 standard rule。

---

## Phase D — Ubiquitous Language Glossary（通用語言詞彙表）

依 `references/ubiquitous_language_template.md`，本詞彙表共 **17 個術語**，皆有 Knowledge card 或 Onion module 引用。

| 術語 (Term) | 定義 (繁中) | 引用來源 |
|---|---|---|
| `EEGSegment` | 一段固定長度之 EEG 訊號片段（256 Hz 採樣率、64 通道、變長秒數），含 raw data + metadata + phoneme onset 標註 | [[F20_LEM_Pretraining_Data_Engineering]]、[[F23_LEM_Channel_Flexibility]]、`domain/eeg_segment.py` |
| `ChannelLayout` | EEG 採集硬體之通道配置（16/23/64/128 ch 四種規格之一，含通道名與 3D 物理座標） | [[F23_LEM_Channel_Flexibility]]、[[P124_Channel-as-Sentence_Tokenization]]、`domain/channel_layout.py` |
| `PhonemeOnset` | 由 Whisper-Forced-Aligner 對齊得之音素起始時間戳（精度 ≤ 30 ms），含 align_confidence 信賴度欄 | [[F22_LEM_Pretraining_Objective]]、`domain/phoneme_onset.py` |
| `Subject` | Anonymized 受試者識別碼，跨資料集統一格式 `s{n}_{corpus_id}`；用於 subject-level split 防洩漏 | [[F20_LEM_Pretraining_Data_Engineering]]、[[L04_LEM_Eval_Pretraining_Feedback_Failure]]、[[F23_LEM_Channel_Flexibility]] |
| `Corpus` | 一個來源資料集之識別（如 `tueg`、`chisco`、`thinking_out_loud` 等 6 個之一），含其授權與引用資訊 | [[F20_LEM_Pretraining_Data_Engineering]]、[[P152_TUEG]] |
| `CorpusUnificationJob` | 一次完整之「raw 訊號 → 規範化張量集」執行單元（**Aggregate Root**），含 6 語料統一、Whisper 對齊、subject-level split 三階段成果 | [[F20_LEM_Pretraining_Data_Engineering]]、[[L04]] |
| `SubjectSplit` | train / val / test 三段之 subject_id frozenset，三者兩兩交集為空集（防洩漏不變式） | [[L04_LEM_Eval_Pretraining_Feedback_Failure]]、`domain/subject_split_rule.py` |
| `SAPLBackboneSpec` | ~150M 參數 Spatio-Temporal Transformer 之純規格 dataclass（n_layers / d_model / n_heads / attention_kind / rotary_base / channel_tokenization） | [[F26_LEM_Backbone_Architecture]]、[[P123_CBraMod]]、[[P124_Channel-as-Sentence_Tokenization]]、`domain/sapl_backbone_spec.py` |
| `PretrainingRun` | 一次完整之三目標聯合預訓練執行單元（**Aggregate Root**），含 status / hyperparameters / loss history / checkpoint 引用 | [[F22_LEM_Pretraining_Objective]]、[[F26_LEM_Backbone_Architecture]] |
| `LossWeights` | 三目標損失之權重組合：`L_mask` 固定為 1.0、`L_subj_adv` 之 `λ(t)` 隨 GRL 排程變化、`L_text_cl` 之 `μ` 為 hyperparameter | [[F22_LEM_Pretraining_Objective]]、[[P144_NeuroLM]] |
| `GRLSchedule` | Gradient Reversal Layer 權重 λ 隨訓練 step 之函數（linear_warmup / cosine 二選一），含 `warmup_steps` 與 `lambda_max` 二參數 | [[P144_NeuroLM]]、`domain/loss_definitions.py::grl_lambda_schedule`、`usecase/grl_schedule_orchestrator.py` |
| `AblationStudy` | 三組 leave-one-out 消融之執行容器（**Aggregate Root**），參照 1 個 main run + 3 個 leave_out run | [[F22_LEM_Pretraining_Objective]] |
| `Checkpoint` | 預訓練完成之模型權重物件（含 weights + tokenizer + config），由 SHA256 + URI 兩欄唯一識別；為 Context 2 → Context 3 之跨 context Value Object | [[F24_LEM_Post_Pretraining_Deployment]] |
| `EvaluationRun` | 一次完整評估執行單元（**Aggregate Root**），綁定一個 checkpoint + 一個 task（open_vocab_bleu1 / bci_iv_2a / tuh） | [[F25_LEM_Evaluation_Benchmarking]]、[[F24_LEM_Post_Pretraining_Deployment]] |
| `BLEU1` | 開放詞彙解碼之 BLEU-1 分數（assertion: SAPL-EEG 較最佳基線高 ≥ 4 pp）；主結果指標 | [[F25_LEM_Evaluation_Benchmarking]]、`domain/metrics.py::bleu_1` |
| `BootstrapCI` | 95% bootstrap 置信區間（n=1000 重抽樣），所有主結果指標必伴隨 | [[F25_LEM_Evaluation_Benchmarking]]、`domain/metrics.py::bootstrap_ci` |
| `BaselineComparison` | 對 [[P135_LaBraM]] / [[P123_CBraMod]] / [[P144_NeuroLM]] 三基準之復現結果，含 `reproduced_below_paper` 旗標供論文措辭保守化用 | [[P135_LaBraM]]、[[P123_CBraMod]]、[[P144_NeuroLM]]、[[F25_LEM_Evaluation_Benchmarking]] |

### 廢棄別名（Deprecated synonyms）

| 別名 | 正式名稱 | 廢棄原因 |
|------|----------|----------|
| `Trial` | `EEGSegment` | 在腦電社群既有用法為「實驗刺激重複單元」，但本專案語境下與 `EEGSegment` 同義；採後者以與 [[F20]] / [[F23]] 之 Knowledge 卡片字彙一致 |
| `Epoch` | `EEGSegment` | MNE-Python 之 `mne.Epochs` 是 Adapter 層實作概念，不應洩漏至 Domain 層語彙；Domain 層只認 `EEGSegment` |

### 跨 context 同名術語消歧

本系統未出現「同一詞於不同 context 含意不同」之衝突。`Subject` 在三個 context 中皆指「受試者」（無 Notification context，故無「信件主旨」歧義）。

---

## Phase E — Domain Events + Context Map（**SKIP**：當前級別為 L1）

> 本步驟推薦級別為 L1，依 `references/ddd_evolution_levels.md` 規範，Phase E 之 Domain Events / Anti-Corruption Layer / Context Map 暫不產出。
>
> 三 context 間採同步流程（單向：Pretraining Data → Foundation Model Training → Evaluation & Deployment），透過 ID-only 跨 aggregate 引用即可滿足當前一致性需求。當 Phase F 列出之 L2 升級訊號（特別是 T2.1 async 跨 context 通訊）觸發時，再行補上 Domain Events 設計。

---

## Phase F — Evolution Triggers（演化觸發訊號）

### 當前級別：L1

### 升級至 L2 之訊號（依 `references/evolution_triggers.md`）

當以下任一訊號觸發時，應重跑 Step 3 升級為 L2：

#### T2.1 — Async 跨 context 通訊（Vernon, *Implementing DDD* Ch. 8）
**訊號**：Foundation Model Training 與 Evaluation & Deployment 兩 context 需 async 反應彼此狀態變化（如 checkpoint 寫入即觸發評估排程而非由人手動觸發 `evaluate` CLI；或 ablation 結果 ready 後觸發 reporter context async 產出 LaTeX 表格）。

**目前未觸發之理由**：本研究流程之觸發節點為「研究者於 sprint X 手動執行某 CLI」（見 UC-1/UC-2/UC-6 §Trigger 欄），單向同步即足夠；CI 自動化僅限於單元測試，不涉及 cross-context event reaction。

**觸發後變更**：補上 `CheckpointReleased`、`EvaluationCompleted`、`AblationStudyReady` 三 Domain Event；subscribers 列表化；改寫部分 Use Case 為事件驅動。

#### T2.2 — Legacy / 外部整合 vocabulary 衝突（Evans Ch. 14 ACL）
**訊號**：需整合某外部系統（如機構 IRB 系統、實驗室原有 BIDS-EEG metadata 庫、Brain4FMs 之 evaluation API），其 vocabulary 與本系統 Ubiquitous Language 嚴重衝突（如外部用 `Session` 指本系統之 `Subject`，且需翻譯）。

**目前未觸發之理由**：所有當前外部依賴（HuggingFace Hub、MNE-Python、Brain4FMs JSON 切分檔、Whisper-Forced-Aligner）皆為現代社群 SDK，其字彙與本系統 Domain 字彙直接對應（已於 step2 Conflict 4/5 處理為 Adapter 層轉換），無重大反腐需求。

**觸發後變更**：在 Context Map 中該關係標記為「Anti-Corruption Layer」；新增 `adapter/{external_system}_acl.py` 模組明確翻譯外部字彙至 Domain 字彙。

#### T2.3 — Strangler Fig 替換（Fowler 2004）
**訊號**：本系統需與既有 LEM 訓練腳本（如某共同作者之 PyTorch native 訓練 loop）共存並逐步替換。

**目前未觸發之理由**：本專案為從零開始建構 SAPL-EEG，無 legacy code 並存問題。

**觸發後變更**：Context Map 標記 legacy context 為 `Conformist` 或 `Anti-Corruption Layer`；遷移計畫 explicit。

#### T2.4 — 多團隊獨立 release cycle（Vernon Ch. 3 Context Maps）
**訊號**：≥ 2 個團隊各自擁有不同 context 並獨立 release（如資料工程外包給合作實驗室、評估外包給 Brain4FMs 維護者）。

**目前未觸發之理由**：所有 3 個 context 屬同一主團隊；協作者（H100 cluster 管理者、ML infra 工程師）為工具人力而非獨立 release owner。

**觸發後變更**：Context Map 標記每個跨團隊邊界之關係類型（`Customer-Supplier` / `Open Host Service` / `Partnership`）；SLA 寫入合約。

#### T2.5 — 分散式 / 微服務邊界（Newman 2015）
**訊號**：某 context 部署為獨立服務（如 evaluation harness 作為 web API 供外部團隊上傳 checkpoint 評估）。

**目前未觸發之理由**：交付物為「論文 + HuggingFace Hub repo + 評估腳本」之單一可重現 package，非 microservice。

**觸發後變更**：每個 context 之公開 API 成為 first-class artifact；OpenAPI / gRPC schema 寫入版本控制。

### 升級訊號之檢核節奏

建議於以下三個時點重跑 Phase A 之觸發訊號掃描：
1. **Step 6 sprint 規劃啟動時**：sprint 規劃可能揭示「跨 sprint 之 context 接力」需要 async event
2. **第 1 次 700 H100h 主結果完成、進入評估階段時**：實際運行可能暴露同步流程之延遲痛點
3. **第 1 篇論文 ready-to-submit 時**：可能需要對外發布 evaluation API，觸發 T2.5

---

## Phase G — Seed Correction（種子修正）

### Step 0 原始 DDD Seed（節錄自 `step0_three_dim_decomposition.md` §2D Intuitive Seeds）

> 預估 3 個 Bounded Context（界限上下文）：（i）**Pretraining Data Pipeline**（負責 6 語料同化 + 強制對齊 + subject-level split）、（ii）**Foundation Model Training**（三目標聯合最佳化、含 GRL 排程與骨幹 forward）、（iii）**Evaluation & Benchmark Harness**（fine-tune、BLEU/BCI-IV-2a/TUH 評估、消融比對）。三者透過 Anti-Corruption Layer（防腐層）解耦——資料側不知模型側，模型側不知評估指標細節（derived from [[F20_LEM_Pretraining_Data_Engineering]] + [[F22_LEM_Pretraining_Objective]] + [[F25_LEM_Evaluation_Benchmarking]]）。

### Step 3 修正

#### ✅ Confirmed（確認支持）

- **3 個 Bounded Context 之數量**：Step 3 維持 3 個 context，與 Seed 預估一致
- **3 個 context 之主題切分**：「資料工程 / 模型訓練 / 評估部署」三分法成立
- **Seed 所列 Knowledge 錨點**（[[F20]] / [[F22]] / [[F25]]）皆為 Step 3 context 之必要錨點

#### 🔁 Refined（精修）

- **Context 命名微調**：
  - Seed: `Pretraining Data Pipeline` → Step 3: **Pretraining Data Engineering Context**（採 [[F20]] 卡片之 plane 名稱「Pretraining Data Engineering」以與 Knowledge 完全對齊；`Pipeline` 屬實作詞而非領域詞）
  - Seed: `Evaluation & Benchmark Harness` → Step 3: **Evaluation & Deployment Context**（補入 Story 4 之發佈職責；`Benchmark Harness` 為 Brain4FMs 屬下之子能力，但本 context 還含開放詞彙評估與檢查點發佈兩項，故拓寬範疇）
- **Story 3（通道彈性 adapter）與 UC-6（消融）之歸屬精修**：Seed 未提及 Story 3 / UC-6 之歸屬；Step 3 明確將其各自拆兩半（資料側 + 模型側 / 訓練側 + 評估側），詳見 Phase B §衝突點處置記錄
- **新增 4 個 Aggregate Root**：Seed 未提及 aggregate；Step 3 為 L1 級別補上 `CorpusUnificationJob` / `PretrainingRun` / `AblationStudy` / `EvaluationRun` 四個 root 並寫明 17 條 invariants

#### 🔄 Overturned（推翻）

- **🔄 SEED CORRECTION — Anti-Corruption Layer 之引入時機**
  - **Step 0 預測**：「三者透過 Anti-Corruption Layer（防腐層）解耦」
  - **Step 3 推翻**：本步驟採 **L1 級別**，依 `references/ddd_evolution_levels.md` 規範，ACL 屬 L2 之機制，**L1 不引入 ACL**。三 context 之解耦改採「跨 aggregate 之 ID-only 引用 + 跨 context Value Object（`Checkpoint`）」即可滿足當前一致性與獨立性需求
  - **理由**：Step 0 之直覺判斷高估了當前耦合風險。實際上三 context 屬同一主團隊、同一 codebase、同步單向流程；ACL 之主要價值在於「翻譯外部 / legacy vocabulary」與「隔離 async 變動」，本系統 vocabulary 已透過 step2 之 Adapter 層處理 fat-entity（MNE `Raw` → `EEGSegment`、HF `Tokenizer` → `AbstractTextEncoder`），無 legacy vocabulary 衝突；流程為同步亦無 async 風險。L2 ACL 之引入時機已寫入 Phase F §T2.2
  - **影響**：下游 Step 5（DevOps）與 Step 6（Sprint Plan）不需排入 ACL 模組之開發 sprint；若 Phase F §T2.2 觸發，再行補上 ACL

---

## Phase H — 自我掃描

### L1 錨定檢核

| 元件 | 數量 | 是否皆有 [[CARD_ID]] 錨點 |
|------|------|--------------------------|
| Bounded Contexts | 3 | ✅ 每 context ≥ 3 個錨點 |
| Aggregate Roots | 4 | ✅ 每 aggregate ≥ 2 個錨點 |
| Ubiquitous Language entries | 17 | ✅ 每 entry ≥ 1 個錨點（Knowledge card 或 Onion module） |
| Evolution Triggers | 5（L1→L2） | ✅ 每 trigger 引用 Fowler / Vernon / Evans / Newman 之具名來源 |
| Seed Correction | 1 confirmed + 2 refined + 1 overturned | ✅ 對應至 Step 0 §DDD Seed 原文與 Step 3 §Phase B/C 之具體段落 |

**Phase H 掃描結果**：本 Step 3 未產生 L1-missing 論述。所有命名與設計選擇皆通過 L1 錨定。詳細追加備註見 `_unsupported_claims.md`。

### Session 狀態更新

`step0_implement_session.json` 已更新：
- `current_step: 3`
- `ddd_level: "L1"`
- `ddd_context_count: 3`
- `ddd_aggregate_count: 4`
- `ddd_event_count: 0`（L1 不產出 Domain Events）

---

## 交叉引用

- 上游 Step 1：`step1_user_stories.md` §Story 1–8 + `step1_use_cases.md` §UC-1/2/6/8
- 上游 Step 2：`step2_architecture_layers.md` § Phase B + Phase C + 衝突點 1–5 + `step2_framework_survey.md`
- 上游 Step 0：`step0_three_dim_decomposition.md` §2D Intuitive Seeds（DDD Seed）+ `step0_knowledge_anchors.md`
- 下游 Step 5（規劃中）：將以本 Step 3 之 3 contexts + 4 aggregates 為依據設計 CI/CD / 監控策略
- 下游 Step 6（規劃中）：將以本 Step 3 之 aggregate invariants 為依據規劃單元測試 sprint，並依 L1→L2 trigger 安排重跑 Step 3 之時點

→ 種子修正紀錄：`_seed_corrections.md`
→ 自我掃描追加：`_unsupported_claims.md` § Step 3 段落
