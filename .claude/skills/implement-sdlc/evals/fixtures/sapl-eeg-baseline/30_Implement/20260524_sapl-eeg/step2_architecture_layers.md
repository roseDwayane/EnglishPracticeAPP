# Step 2 — Onion 架構分層（SAPL-EEG）

> **上游來源**：`step2_framework_survey.md`（primary = PyTorch Lightning，搭配 HuggingFace transformers + MNE-Python + Braindecode）
> **Knowledge 鎖定**：`step0_knowledge_anchors.md` 之 35 張卡片
> **產出語言**：繁體中文（Rule 6）
> **框架降級狀態**：否（primary framework anchored）

---

## Phase B — Onion 4 層對應表

以 **PyTorch Lightning（system）+ HuggingFace transformers（model / tokenizer）+ MNE-Python（EEG I/O）+ Braindecode（baseline 模型族）** 為框架組合，將其原生分層對應至洋蔥架構之 4 層（Entities / Use Cases / Interface Adapters / Frameworks & Drivers）：

| 洋蔥層 | Lightning + HF + MNE + Braindecode 對應 | 範例 module 命名 |
|---|---|---|
| **Entities / Domain** | 純 dataclass 表示資料規約與模型 spec；EEG segment metadata；三損失純數學定義（不含 `torch`）；subject-level split 規則；phoneme alignment 規則 | `domain/eeg_segment.py`、`domain/sapl_backbone_spec.py`、`domain/loss_definitions.py`、`domain/subject_split_rule.py`、`domain/phoneme_alignment_rule.py`、`domain/metrics.py` |
| **Use Cases / Application** | `LightningModule.training_step` 內部之 use-case 邏輯抽出為純 orchestrator；`LightningDataModule.setup` 內部之 corpus-unify 邏輯抽出為純 orchestrator；含抽象 ABC：`AbstractRawCorpusLoader` / `AbstractCheckpointStorage` / `AbstractForcedAligner` / `AbstractMetricLogger` | `usecase/corpus_unify_pipeline.py`、`usecase/sapl_pretrain_pipeline.py`、`usecase/grl_schedule_orchestrator.py`、`usecase/eval_open_vocab_pipeline.py`、`usecase/ablation_leave_one_out.py`、`usecase/abstract_loader.py`、`usecase/abstract_storage.py` |
| **Interface Adapters** | MNE `Raw` / `Epochs` ↔ `EEGSegment` 轉換器；Whisper-Forced-Aligner client；HuggingFace `Tokenizer` wrapper；wandb / TensorBoard logger；HF Hub uploader；Brain4FMs 切分檔讀取器；Braindecode baseline 模型載入器 | `adapter/mne_raw_loader.py`、`adapter/mne_ica_wrapper.py`、`adapter/whisper_aligner_client.py`、`adapter/hf_tokenizer.py`、`adapter/wandb_logger.py`、`adapter/hf_hub_uploader.py`、`adapter/brain4fms_split_reader.py`、`adapter/braindecode_baseline_loader.py` |
| **Frameworks & Drivers** | `nn.Module` 子類（Spatio-Temporal Transformer impl，含 criss-cross attention + rotary embeddings + channel-as-sentence tokenization）；`LightningModule` 具體子類；`pl.Trainer` 呼叫；GRL 自訂 `torch.autograd.Function`；HF `PreTrainedModel` 之 from_pretrained 凍結文本編碼器；CUDA / NCCL DDP backend；Hydra config 載入入口 | `infra/torch/sapl_transformer_impl.py`、`infra/torch/criss_cross_attention.py`、`infra/torch/rotary_embedding.py`、`infra/torch/gradient_reversal_fn.py`、`infra/lightning/sapl_module.py`、`infra/lightning/sapl_datamodule.py`、`infra/hydra/config_loader.py`、`scripts/train.py`（Hydra entrypoint） |

---

## §衝突點（Conflict Points）

每個框架都會在洋蔥邊界產生模糊；以下逐一指明 SAPL-EEG 設計上的衝突與解決方式：

### 衝突 1：`nn.Module` 既是 Domain（架構數學）又是 Framework（繼承 torch）

- **問題**：[[F26_LEM_Backbone_Architecture]] 中之 Spatio-Temporal Transformer 既是「模型 spec」（層數、維度、注意力型態、rotary 配置）又是「執行體」（繼承 `nn.Module`、跑 GPU forward）
- **解決**：拆分為 `domain/sapl_backbone_spec.py`（純 dataclass：`SAPLBackboneSpec(n_layers, d_model, n_heads, attention_kind="criss_cross", rotary_base=10000, channel_tokenization="channel_as_sentence")`） + `infra/torch/sapl_transformer_impl.py`（`class SAPLTransformer(nn.Module)`，建構子接收 spec）
- **效益**：Spec 可 YAML / JSON 序列化；Domain 單元測試可驗證 spec 一致性（如 `d_model % n_heads == 0`）而不需 GPU；切換到 JAX 時僅需新增 `infra/jax/sapl_transformer_impl.py`，Domain 與 Use Case 不動

### 衝突 2：三損失公式（[[F22_LEM_Pretraining_Objective]]）的 Domain ↔ Framework 邊界

- **問題**：`L_mask` / `L_subj_adv` / `L_text_cl` 之數學定義屬 Domain，但實際梯度計算需要 `torch.autograd`；尤其 GRL 之 `gradient_reversal` 是 `torch.autograd.Function` 子類（典型 Framework artifact）
- **解決**：
  - `domain/loss_definitions.py`：以純 numpy / 數學算式描述三損失（含 GRL 之 `\lambda(t)` 排程函數），可獨立驗證 `λ_schedule(t=5000)` 在 `[0.4, 0.6]` 區間
  - `infra/torch/gradient_reversal_fn.py`：實作 `class GradientReversalFn(torch.autograd.Function)` 與其前向 / 反向方法
  - `infra/lightning/sapl_module.py` 之 `training_step`：依 Domain 公式組裝實際 loss tensor 並回傳 `pl.Trainer`
- **效益**：UC-8（GRL 排程穩定化）之單元測試（Scenario 1：step 5000 時 λ ∈ [0.4, 0.6]）可純 Domain 完成，無需 GPU；UC-2 主預訓練之爆炸偵測（Scenario 2：cosine 相似度監控）由 Lightning callback 處理，屬 Adapter / Framework 層

### 衝突 3：`LightningModule` 既是 Application（training_step 流程）又是 Framework（繼承 pl.LightningModule）

- **問題**：`pl.LightningModule.training_step` 是 Lightning 框架要求的 method，但其內容是「協調 Domain 物件 + 呼叫 ABC」的 Use Case 邏輯
- **解決**：
  - `usecase/sapl_pretrain_pipeline.py`：定義 `SAPLPretrainPipeline` 純 class（不繼承任何框架），含 `compute_joint_loss(segment_batch, backbone_spec, λ_value) -> dict[str, float]`
  - `infra/lightning/sapl_module.py`：`class SAPLLightningModule(pl.LightningModule)`，其 `training_step` 委派至 `SAPLPretrainPipeline` 完成業務邏輯，僅負責「將 Domain 純值轉為 torch tensor + 處理裝置 / 精度」
- **效益**：要切換為純 PyTorch loop 或 `accelerate` 時，僅需新增 `infra/torch/native_train_loop.py` 包裝同一個 `SAPLPretrainPipeline`，Application 與 Domain 不動

### 衝突 4：MNE `Epochs` 為 fat-entity（資料 + metadata + 存取方法）

- **問題**：[[F20_LEM_Pretraining_Data_Engineering]] 之 6 語料統一前處理需大量使用 `mne.io.read_raw_*` 與 `mne.preprocessing.ICA`，這些 API 直接返回 `Raw` / `Epochs` 物件（包含對外部檔案的隱式引用、numpy memmap、metadata dict）
- **解決**：
  - Adapter 層 `adapter/mne_raw_loader.py` 之 `load_raw_and_normalize(corpus_id) -> list[EEGSegment]` 在內部呼叫 MNE，但**對外只回傳純 dataclass `EEGSegment`**（含 `sampling_rate=256`、`n_channels=64`、`data: np.ndarray`、`phoneme_onsets: list[float]`、`subject_id: str`、`corpus_id: str`、`low_align_conf: bool`）
  - Domain 層所有計算（split / mask / contrastive sampling）僅操作 `EEGSegment` dataclass
- **效益**：Domain 單元測試可用 `EEGSegment(data=np.random.randn(64, 1024), ...)` 直接構造 fixture；Q5（拔掉一半語料）可由 fake adapter 注入

### 衝突 5：HF `Tokenizer` 既是 Adapter（凍結文本編碼器之介面）又承載 Framework 細節（BPE / SentencePiece backend）

- **問題**：SAPL-EEG 之 EEG-文本對比損失（L_text_cl）需呼叫凍結之多語言文本編碼器（透過 HF `AutoTokenizer.from_pretrained(...)`）對對應 transcript 編碼
- **解決**：
  - Adapter 層 `adapter/hf_tokenizer.py`：定義 `class HFFrozenTextEncoder(AbstractTextEncoder)`，實作 `encode(texts: list[str]) -> np.ndarray`（返回 np.ndarray 而非 torch tensor，邊界乾淨）
  - Application 之 `SAPLPretrainPipeline` 僅持有 `AbstractTextEncoder` ABC
- **效益**：Q4（換 framework）成立 — 從 HF 換成 mT5 或自訓 tokenizer 只需替換 Adapter 實作

---

## §Trade-offs（折衷說明）

1. **不使用 HF `Trainer`**：選擇 Lightning `pl.Trainer` 是為了取得更明確的 callback 細粒度（`on_before_optimizer_step` / `on_train_batch_end`），對應 UC-8 之「梯度衝突 / 爆炸偵測」告警需求。代價：HF 社群有更多 `Trainer`-相容的範本可直接套用，自行整合 Lightning + HF model 需額外配置 collate_fn 與 optimizer scheduling
2. **不使用 Lightning-Hydra-template 全套**：該範本最新 release 為 2023-09，雖然社群仍活躍，但與 Lightning 2.6.4 之新 API（`pl.LightningCLI` v2、`Fabric`）有落差；採取「以該範本為結構靈感、實際依賴 Lightning + Hydra 各自最新版」策略
3. **MNE Adapter 之轉換成本**：將 MNE `Epochs` 轉為純 `EEGSegment` dataclass 每次需要 `np.copy()`，對 1.5M 樣本而言記憶體與時間開銷不可忽略；折衷：在 Adapter 層使用 lazy iterator + WebDataset / HDF5 streaming，僅在批次切換時實體化
4. **不採用 Braindecode 為 backbone**：雖然 Braindecode 提供 [[P135_LaBraM]] / [[P123_CBraMod]] / [[P114_BENDR]] 之社群實作（可作為 baseline），但 SAPL-EEG 的 ~150M 規模 + criss-cross attention + rotary 組合在 Braindecode 中無對應 — 仍須在 `infra/torch/sapl_transformer_impl.py` 自行實作

---

## Phase C — Domain Modeling 與分層 Module 列表

### Entities / Domain Layer

**Modules（擬命名）**：

- `domain/eeg_segment.py` — `EEGSegment` 純 dataclass [[F20_LEM_Pretraining_Data_Engineering]]、[[F23_LEM_Channel_Flexibility]]：欄位 `data: np.ndarray (n_channels, n_samples)`、`sampling_rate: int = 256`、`channel_layout: ChannelLayout`、`phoneme_onsets: list[PhonemeOnset]`、`subject_id: str`、`corpus_id: str`、`low_align_conf: bool`
- `domain/channel_layout.py` — `ChannelLayout` 純 dataclass [[F23_LEM_Channel_Flexibility]]、[[P124_Channel-as-Sentence_Tokenization]]、[[P116_BIOT]]：欄位 `n_channels: int (16|23|64|128)`、`channel_names: list[str]`、`channel_positions_3d: np.ndarray | None`、`channel_mask: np.ndarray`
- `domain/phoneme_onset.py` — `PhonemeOnset` 純 dataclass [[F22_LEM_Pretraining_Objective]]：欄位 `time_s: float`、`phoneme_id: str`、`align_confidence: float`、`text_token: str`
- `domain/sapl_backbone_spec.py` — `SAPLBackboneSpec` 純 dataclass [[F26_LEM_Backbone_Architecture]]、[[P123_CBraMod]]、[[P124_Channel-as-Sentence_Tokenization]]：欄位 `n_layers: int`、`d_model: int`、`n_heads: int`、`attention_kind: Literal["criss_cross", "vanilla"]`、`rotary_base: int`、`channel_tokenization: Literal["channel_as_sentence", "4d_physical"]`、`d_text: int`
- `domain/loss_definitions.py` — 三損失純數學定義 [[F22_LEM_Pretraining_Objective]]、[[P137_MAE]]、[[P144_NeuroLM]]、[[P114_BENDR]]：函式 `mask_objective(segment, mask_indices)`、`subject_adversarial_objective(latent, subject_id, lambda_t)`、`text_contrastive_objective(eeg_latent, text_latent, temperature)`、`grl_lambda_schedule(step, warmup_steps, lambda_max)`
- `domain/subject_split_rule.py` — subject-level split 防洩漏規則 [[F20_LEM_Pretraining_Data_Engineering]]、[[L04_LEM_Eval_Pretraining_Feedback_Failure]]：函式 `split_by_subject(segments, ratios=(0.7, 0.15, 0.15), seed: int) -> dict[str, list[str]]`，斷言三分區 subject_id 不重疊
- `domain/phoneme_alignment_rule.py` — 對齊規則 [[F22_LEM_Pretraining_Objective]]、[[L04_LEM_Eval_Pretraining_Feedback_Failure]]：函式 `is_low_confidence(onset: PhonemeOnset, threshold: float = 0.7) -> bool`、`compute_mask_indices(segment, ratio: float, anchor: Literal["phoneme_onset", "random"]) -> np.ndarray`
- `domain/metrics.py` — 評估指標純定義 [[F25_LEM_Evaluation_Benchmarking]]、[[P118_Brain4FMs]]：`bleu_1(pred_tokens, ref_tokens) -> float`、`cohen_kappa(y_true, y_pred) -> float`、`event_f1(events_pred, events_true, tolerance_s) -> float`、`bootstrap_ci(metric_fn, samples, n_bootstrap: int = 1000) -> tuple[float, float, float]`
- `domain/exceptions.py` — domain 例外：`InvalidPhonemeAlignmentError`、`SubjectLeakageError`、`ChannelMismatchError`

**可以 import**：
- Python standard library（`dataclasses`、`typing`、`enum`）
- `numpy`、`scipy.stats`（純數學）
- 本層其他 module

**嚴禁 import**：
- `torch` / `tensorflow` / `jax` / `lightning` / `transformers` / `mne` / `braindecode`
- `requests` / `boto3` / `wandb` / `h5py`（任何 I/O）
- 任何外層 module（`usecase.*` / `adapter.*` / `infra.*`）

### Use Cases / Application Layer

**Modules（擬命名）**：

- `usecase/abstract_loader.py` — ABC：`AbstractRawCorpusLoader.load_raw(corpus_id) -> Iterator[EEGSegment]`、`AbstractForcedAligner.align(audio, transcript) -> list[PhonemeOnset]`
- `usecase/abstract_storage.py` — ABC：`AbstractCheckpointStorage.save(state_dict, key) -> str`、`AbstractCheckpointStorage.load(key) -> dict`、`AbstractMetricLogger.log(metrics: dict, step: int)`
- `usecase/abstract_text_encoder.py` — ABC：`AbstractTextEncoder.encode(texts: list[str]) -> np.ndarray`
- `usecase/corpus_unify_pipeline.py` — UC-1 流程 [[F20_LEM_Pretraining_Data_Engineering]]：協調 `AbstractRawCorpusLoader` + `AbstractForcedAligner` + `domain.subject_split_rule` 產出規範化張量集
- `usecase/sapl_pretrain_pipeline.py` — UC-2 流程 [[F22_LEM_Pretraining_Objective]]、[[F26_LEM_Backbone_Architecture]]：`compute_joint_loss(segment_batch, backbone_spec, λ_value)` 委派至 `domain.loss_definitions`
- `usecase/grl_schedule_orchestrator.py` — UC-8 流程 [[P144_NeuroLM]]：包裝 `domain.loss_definitions.grl_lambda_schedule` + 監控告警觸發策略
- `usecase/eval_open_vocab_pipeline.py` — Story 5 流程 [[F25_LEM_Evaluation_Benchmarking]]：協調 `domain.metrics.bleu_1` + `domain.metrics.bootstrap_ci` + `AbstractCheckpointStorage`
- `usecase/ablation_leave_one_out.py` — UC-6 流程 [[F22_LEM_Pretraining_Objective]]：協調 3 組消融排程，產出對照表
- `usecase/eval_brain4fms.py` — Story 7 流程 [[P118_Brain4FMs]]、[[F25_LEM_Evaluation_Benchmarking]]：對應 Brain4FMs 2026 切分之 Cohen's κ / event_f1 評估
- `usecase/release_checkpoint.py` — Story 4 流程 [[F24_LEM_Post_Pretraining_Deployment]]：協調 `AbstractCheckpointStorage` + `AbstractMetricLogger` 產出 hub 三檔

**可以 import**：
- `domain.*`
- 本層其他 module（ABC + 其他 usecase）
- Python stdlib、numpy

**嚴禁 import**：
- 具體 framework（`torch` / `lightning` / `transformers` / `mne` / `wandb`）
- `adapter.*` / `infra.*`

### Interface Adapters Layer

**Modules（擬命名）**：

- `adapter/mne_raw_loader.py` — 實作 `AbstractRawCorpusLoader`，內部呼叫 `mne.io.read_raw_*`、轉為 `EEGSegment`
- `adapter/mne_ica_wrapper.py` — 64 ch ICA 規範化前處理（`mne.preprocessing.ICA`），對外回傳純 numpy
- `adapter/whisper_aligner_client.py` — 實作 `AbstractForcedAligner`，包裝 Whisper-Forced-Aligner CLI / Python API
- `adapter/hf_tokenizer.py` — 實作 `AbstractTextEncoder`，內部使用 `transformers.AutoTokenizer + AutoModel`（凍結）
- `adapter/wandb_logger.py` — 實作 `AbstractMetricLogger`，內部呼叫 `wandb.log`
- `adapter/hf_hub_uploader.py` — 實作 `release_checkpoint` 所需之 hub I/O，呼叫 `huggingface_hub.HfApi`
- `adapter/local_checkpoint_storage.py` — 實作 `AbstractCheckpointStorage`，本地 / NFS / S3 三後端
- `adapter/brain4fms_split_reader.py` — 讀取 [[P118_Brain4FMs]] 2026 切分 JSON、對應 subject_id
- `adapter/braindecode_baseline_loader.py` — 載入 [[P135_LaBraM]] / [[P123_CBraMod]] / [[P144_NeuroLM]] 之 Braindecode 社群實作（baseline 復現用）
- `adapter/webdataset_streamer.py` — 將 `EEGSegment` 集合寫成 WebDataset / HDF5 串流檔

**可以 import**：
- `domain.*`、`usecase.abstract_*`
- 具體框架（`mne` / `transformers` / `wandb` / `huggingface_hub` / `braindecode` / `h5py` / `webdataset`）
- numpy、stdlib

**嚴禁 import**：
- `infra.*`（不可直接呼叫 Lightning Trainer 或 torch.cuda）
- Application 之具體 use case 類（只能 import ABC）

### Frameworks & Drivers Layer

**Modules（擬命名）**：

- `infra/torch/sapl_transformer_impl.py` — `class SAPLTransformer(nn.Module)`：建構子接 `SAPLBackboneSpec`、實作 forward
- `infra/torch/criss_cross_attention.py` — criss-cross attention impl（[[P123_CBraMod]] 譜系）
- `infra/torch/rotary_embedding.py` — rotary positional embedding impl
- `infra/torch/channel_as_sentence_adapter.py` — 通道彈性 adapter impl（[[P124_Channel-as-Sentence_Tokenization]]、[[P116_BIOT]]）
- `infra/torch/four_d_physical_pe.py` — 對照方案 impl（[[P113_4D_Physical_Positional_Encoding]]）
- `infra/torch/gradient_reversal_fn.py` — `class GradientReversalFn(torch.autograd.Function)`
- `infra/lightning/sapl_module.py` — `class SAPLLightningModule(pl.LightningModule)`：`training_step` 委派至 `usecase.sapl_pretrain_pipeline`
- `infra/lightning/sapl_datamodule.py` — `class SAPLDataModule(pl.LightningDataModule)`：`setup` 委派至 `usecase.corpus_unify_pipeline`
- `infra/lightning/grl_monitor_callback.py` — `class GRLMonitorCallback(pl.Callback)`：實作 UC-8 之 `on_before_optimizer_step` 衝突偵測 + `on_train_batch_end` 爆炸告警
- `infra/lightning/checkpoint_callback.py` — UC-2 之 best / latest checkpoint 策略
- `infra/hydra/config_loader.py` — Hydra 入口，定義 `@hydra.main(...)` decorator 與 config schema
- `scripts/train.py` — 主入口 CLI：載入 Hydra config → 建構 `pl.Trainer` + `SAPLLightningModule` + `SAPLDataModule` → 呼叫 `trainer.fit()`
- `scripts/evaluate.py` — Story 5 / 7 評估入口
- `scripts/ablation.py` — UC-6 消融入口
- `scripts/release.py` — Story 4 發佈入口

**可以 import**：
- 任何東西（Domain、Use Case、Adapter、所有框架）
- 但 outward-facing 程式碼（其他 layer）不可反向 import 本層

**嚴禁**：
- 將本層之具體類別 export 給 Domain / Use Case 直接使用
- 在本層內定義業務規則（業務規則屬 Domain）

---

## L1 錨定自我掃描

本 step2_architecture_layers.md 之領域概念命名均通過 L1 錨定：

- `EEGSegment` / `ChannelLayout` / `PhonemeOnset` → [[F20_LEM_Pretraining_Data_Engineering]] + [[F23_LEM_Channel_Flexibility]]
- `SAPLBackboneSpec` → [[F26_LEM_Backbone_Architecture]] + [[P123_CBraMod]]
- 三損失（`mask_objective` / `subject_adversarial_objective` / `text_contrastive_objective`）→ [[F22_LEM_Pretraining_Objective]] + [[P137_MAE]] + [[P144_NeuroLM]] + [[P114_BENDR]]
- `grl_lambda_schedule` → [[P144_NeuroLM]]（gradient-reversal 對齊範式）
- `subject_split_rule` → [[L04_LEM_Eval_Pretraining_Feedback_Failure]] + [[F20_LEM_Pretraining_Data_Engineering]]
- `channel_as_sentence_adapter` / `four_d_physical_pe` → [[P124_Channel-as-Sentence_Tokenization]] + [[P116_BIOT]] + [[P113_4D_Physical_Positional_Encoding]]
- 評估指標（BLEU / Cohen's κ / event_f1）→ [[F25_LEM_Evaluation_Benchmarking]] + [[P118_Brain4FMs]]
- baseline 載入（LaBraM / CBraMod / NeuroLM / BENDR）→ [[P135_LaBraM]] + [[P123_CBraMod]] + [[P144_NeuroLM]] + [[P114_BENDR]]

無 L1-missing 之領域概念命名。詳細自我掃描追加見 `_unsupported_claims.md`。

→ Phase D 之依賴規則檢查與 Unplug Test 詳見 `step2_dependency_check.md`。
