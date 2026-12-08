# Step 2 — 依賴規則檢查 + 拔除插頭測試（SAPL-EEG）

> **上游來源**：`step2_architecture_layers.md`（4 層 module 清單 + 5 個衝突點解決）
> **產出語言**：繁體中文（Rule 6）

---

## D1 — 依賴規則檢查（Dependency Rule Check）

逐 module 列出預期 import 並判斷是否違反洋蔥之「outer → inner 單向依賴」規則：

| Module | Layer | 預期 imports | 是否違規 | 修正建議 |
|---|---|---|---|---|
| `domain/eeg_segment.py` | Domain | `dataclasses`, `numpy`, `domain.channel_layout`, `domain.phoneme_onset` | ✅ 無違規 | — |
| `domain/channel_layout.py` | Domain | `dataclasses`, `numpy`, `enum`, `typing` | ✅ 無違規 | — |
| `domain/phoneme_onset.py` | Domain | `dataclasses`, `typing` | ✅ 無違規 | — |
| `domain/sapl_backbone_spec.py` | Domain | `dataclasses`, `typing` | ✅ 無違規 | — |
| `domain/loss_definitions.py` | Domain | `numpy`, `domain.eeg_segment`, `domain.sapl_backbone_spec` | ✅ 無違規（注意：不可 import torch） | — |
| `domain/subject_split_rule.py` | Domain | `numpy`, `random`, `domain.eeg_segment`, `domain.exceptions` | ✅ 無違規 | — |
| `domain/phoneme_alignment_rule.py` | Domain | `numpy`, `domain.eeg_segment`, `domain.phoneme_onset` | ✅ 無違規 | — |
| `domain/metrics.py` | Domain | `numpy`, `scipy.stats` (僅 bootstrap) | ✅ 無違規 | — |
| `domain/exceptions.py` | Domain | `typing` | ✅ 無違規 | — |
| `usecase/abstract_loader.py` | Application | `abc`, `typing`, `domain.eeg_segment`, `domain.phoneme_onset` | ✅ 無違規 | — |
| `usecase/abstract_storage.py` | Application | `abc`, `typing` | ✅ 無違規 | — |
| `usecase/abstract_text_encoder.py` | Application | `abc`, `numpy` | ✅ 無違規 | — |
| `usecase/corpus_unify_pipeline.py` | Application | `domain.*`, `usecase.abstract_loader`, `usecase.abstract_storage` | ✅ 無違規 | — |
| `usecase/sapl_pretrain_pipeline.py` | Application | `domain.loss_definitions`, `domain.sapl_backbone_spec`, `usecase.abstract_text_encoder`, `usecase.abstract_storage` | ✅ 無違規 | — |
| `usecase/grl_schedule_orchestrator.py` | Application | `domain.loss_definitions`, `usecase.abstract_storage` (for alert events) | ✅ 無違規 | — |
| `usecase/eval_open_vocab_pipeline.py` | Application | `domain.metrics`, `usecase.abstract_storage`, `usecase.abstract_text_encoder` | ✅ 無違規 | — |
| `usecase/ablation_leave_one_out.py` | Application | `usecase.sapl_pretrain_pipeline`, `usecase.eval_open_vocab_pipeline`, `domain.metrics` | ✅ 無違規 | — |
| `usecase/eval_brain4fms.py` | Application | `domain.metrics`, `usecase.abstract_storage`, `usecase.abstract_loader`（brain4fms split adapter ABC） | ✅ 無違規 | — |
| `usecase/release_checkpoint.py` | Application | `usecase.abstract_storage`, `domain.sapl_backbone_spec` | ✅ 無違規 | — |
| `adapter/mne_raw_loader.py` | Adapter | `mne`, `numpy`, `domain.eeg_segment`, `domain.channel_layout`, `usecase.abstract_loader` | ✅ 無違規（Adapter 實作 ABC，可 import Domain dataclass 作為回傳型別） | — |
| `adapter/mne_ica_wrapper.py` | Adapter | `mne.preprocessing`, `numpy` | ✅ 無違規 | — |
| `adapter/whisper_aligner_client.py` | Adapter | `whisper`, `subprocess`, `domain.phoneme_onset`, `usecase.abstract_loader` | ✅ 無違規 | — |
| `adapter/hf_tokenizer.py` | Adapter | `transformers`, `torch` (僅 forward inference，不訓練)、`numpy`, `usecase.abstract_text_encoder` | ⚠️ **邊界灰區** | Adapter 可使用 `torch` 做 forward inference 並轉回 `numpy.ndarray`；確保不向 Application / Domain 暴露 `torch.Tensor` |
| `adapter/wandb_logger.py` | Adapter | `wandb`, `usecase.abstract_storage` | ✅ 無違規 | — |
| `adapter/hf_hub_uploader.py` | Adapter | `huggingface_hub`, `usecase.abstract_storage` | ✅ 無違規 | — |
| `adapter/local_checkpoint_storage.py` | Adapter | `pathlib`, `safetensors`, `usecase.abstract_storage` | ✅ 無違規 | — |
| `adapter/brain4fms_split_reader.py` | Adapter | `json`, `pathlib`, `domain.eeg_segment` | ✅ 無違規 | — |
| `adapter/braindecode_baseline_loader.py` | Adapter | `braindecode`, `torch`, `usecase.abstract_storage` | ✅ 無違規（同上：torch 用於載入 baseline 權重） | — |
| `adapter/webdataset_streamer.py` | Adapter | `webdataset` / `h5py`, `numpy`, `domain.eeg_segment` | ✅ 無違規 | — |
| `infra/torch/sapl_transformer_impl.py` | Framework | `torch`, `torch.nn`, `domain.sapl_backbone_spec`, `infra.torch.criss_cross_attention`, `infra.torch.rotary_embedding`, `infra.torch.channel_as_sentence_adapter` | ✅ 無違規（Framework 可 import Domain dataclass 作為建構子參數） | — |
| `infra/torch/criss_cross_attention.py` | Framework | `torch`, `torch.nn` | ✅ 無違規 | — |
| `infra/torch/rotary_embedding.py` | Framework | `torch` | ✅ 無違規 | — |
| `infra/torch/channel_as_sentence_adapter.py` | Framework | `torch.nn`, `domain.channel_layout` | ✅ 無違規 | — |
| `infra/torch/four_d_physical_pe.py` | Framework | `torch`, `domain.channel_layout` | ✅ 無違規 | — |
| `infra/torch/gradient_reversal_fn.py` | Framework | `torch.autograd` | ✅ 無違規 | — |
| `infra/lightning/sapl_module.py` | Framework | `lightning`, `torch`, `usecase.sapl_pretrain_pipeline`, `usecase.grl_schedule_orchestrator`, `infra.torch.sapl_transformer_impl`, `infra.torch.gradient_reversal_fn` | ✅ 無違規 | — |
| `infra/lightning/sapl_datamodule.py` | Framework | `lightning`, `torch.utils.data`, `usecase.corpus_unify_pipeline`, `adapter.webdataset_streamer` | ⚠️ **邊界灰區** | Framework import Adapter 是被允許的方向；但若 Adapter 需要在 collate_fn 中被反呼叫，須以注入方式而非全域引用 |
| `infra/lightning/grl_monitor_callback.py` | Framework | `lightning`, `torch`, `usecase.grl_schedule_orchestrator` | ✅ 無違規 | — |
| `infra/lightning/checkpoint_callback.py` | Framework | `lightning`, `adapter.local_checkpoint_storage`, `adapter.hf_hub_uploader` | ✅ 無違規 | — |
| `infra/hydra/config_loader.py` | Framework | `hydra`, `omegaconf`, `domain.sapl_backbone_spec`（schema 反射） | ✅ 無違規 | — |
| `scripts/train.py` | Framework (entrypoint) | `hydra`, `lightning`, `infra.lightning.*`, `infra.hydra.config_loader`, `adapter.*` | ✅ 無違規（entrypoint 可組裝任何下游層） | — |
| `scripts/evaluate.py` | Framework (entrypoint) | `hydra`, `usecase.eval_open_vocab_pipeline`, `usecase.eval_brain4fms`, `adapter.*` | ✅ 無違規 | — |
| `scripts/ablation.py` | Framework (entrypoint) | `hydra`, `usecase.ablation_leave_one_out`, `infra.lightning.*` | ✅ 無違規 | — |
| `scripts/release.py` | Framework (entrypoint) | `usecase.release_checkpoint`, `adapter.hf_hub_uploader`, `adapter.local_checkpoint_storage` | ✅ 無違規 | — |

**統計**：
- 檢查 module 數：**42**
- 違規（紅燈）：**0**
- 邊界灰區（黃燈）：**2**（`adapter/hf_tokenizer.py` 之 torch forward inference、`infra/lightning/sapl_datamodule.py` 之 collate 注入）— 皆已記錄修正方針，不視為違規

**結論**：依規則層級嚴格度而言，**目前設計無依賴反向違規**。兩處灰區皆屬「Adapter 內部使用框架做 inference 而對外回傳純值」之合理應用，並非洋蔥反 pattern。

---

## D2 — 拔除插頭測試（Unplug Test）

依 `references/unplug_test_checklist.md` 之 10 題逐一回答（本專案為 ML 研究 pipeline，Q3 / Q5 / Q6 / Q7 / Q10 為高相關；Q1 / Q2 / Q4 必跑；Q8 / Q9 為低相關但仍簡答）：

### Q1：拔掉資料庫

**問**：若把 PostgreSQL 換成純記憶體 `dict`，Domain 層的單元測試還能跑嗎？

**答**：**是**。本專案無關聯式資料庫；持久化僅有：（a）`EEGSegment` 集合之 WebDataset / HDF5 串流檔（Adapter 層 `adapter/webdataset_streamer.py`）、（b）checkpoint 檔（Adapter 層 `adapter/local_checkpoint_storage.py`）、（c）Brain4FMs 切分 JSON。Domain 層僅 import `dataclasses` / `numpy` / `scipy.stats`，所有持久化透過 `usecase/abstract_storage.py` 之 ABC。記憶體 `dict` 實作可作為 fake repo 注入 Use Case 測試（如 `InMemoryCheckpointStorage`）。

**證據**：D1 表中 9 個 `domain/*.py` 之 import 皆通過依賴規則檢查；無 `psycopg2` / `sqlalchemy` 出現。

### Q2：拔掉外部 API

**問**：若把 HuggingFace Hub / Whisper-Forced-Aligner / wandb 換成假回應，Application 層的 use cases 還能執行嗎？

**答**：**是**。Application 之 6 個具體 pipeline（`corpus_unify_pipeline` / `sapl_pretrain_pipeline` / `grl_schedule_orchestrator` / `eval_open_vocab_pipeline` / `ablation_leave_one_out` / `release_checkpoint`）皆透過 ABC（`AbstractRawCorpusLoader` / `AbstractForcedAligner` / `AbstractTextEncoder` / `AbstractCheckpointStorage` / `AbstractMetricLogger`）與外部互動。可注入：
- `FakeRawCorpusLoader`（返回 50 個合成 `EEGSegment`）
- `FakeForcedAligner`（返回固定 phoneme onset 序列）
- `FakeTextEncoder`（返回固定維度隨機 numpy 向量）
- `InMemoryCheckpointStorage`
- `NullMetricLogger`

UC-1（corpus unify）、UC-6（ablation）、UC-8（GRL 排程）之核心邏輯皆可純測試而不接觸真 hub。

### Q3：拔掉 UI / Web API

**問**：若把整個 Web API 拔掉，改成只能從 CLI 呼叫 use cases，Application 層需要改寫嗎？

**答**：**否**。本專案本來就不提供 Web API；所有入口為 CLI（`scripts/train.py` / `scripts/evaluate.py` / `scripts/ablation.py` / `scripts/release.py`），透過 Hydra 載入 config 後組裝 Lightning + Adapter。若未來要加 REST API（例如向 Brain4FMs leaderboard 提交結果），只需新增 `infra/web/fastapi_app.py` 呼叫同一組 use case，Application 與 Domain 不動。

### Q4：拔掉框架本身

**問**：若把 PyTorch 換成 JAX，或 Lightning 換成 `accelerate`，Domain 層需要改寫嗎？應用層呢？

**答**：
- **Domain 層**：**不需要改寫**。`domain/sapl_backbone_spec.py` 是純 dataclass、`domain/loss_definitions.py` 是純 numpy 數學定義（包含 GRL 之 λ 排程函數）— 與 torch / JAX 無關。
- **Application 層**：**不需要改寫**。`usecase/sapl_pretrain_pipeline.py` 僅組裝 Domain 公式 + 抽象 storage / encoder ABC，不知道實際 tensor 後端。
- **Adapter 層**：**部分改寫**。`adapter/hf_tokenizer.py` 與 `adapter/braindecode_baseline_loader.py` 內部使用 torch forward inference，換到 JAX 需重寫；但其對外介面（回傳 `np.ndarray`）不變，下游 Application 無感。
- **Framework 層**：**完全改寫**。`infra/torch/*` → `infra/jax/*`；`infra/lightning/*` → `infra/jax_train/*`（或 `infra/accelerate/*`）。這正是洋蔥架構期望的「衝擊隔離於外層」結果。

**結論**：本設計通過框架切換之 Q4 測試，無 framework 依賴反向洩漏至 Domain / Application。

### Q5：拔掉一半的資料來源

**問**：若 6 個 EEG 語料中有 2 個下載連結失效，Domain 層的測試還能跑嗎？

**答**：**是**。Domain 層測試使用 `EEGSegment(data=np.random.randn(64, 1024), ...)` fixtures，不接觸真實下載；UC-1（corpus unify）測試使用 `FakeRawCorpusLoader` 注入。真實下載失敗會在 Adapter 層 `adapter/mne_raw_loader.py` 之整合測試暴露，可獨立修補（如新增鏡像 URL fallback、IRB 申請流程）而不影響其他層。

### Q6：拔掉 GPU

**問**：若把訓練從 GPU 換成 CPU，Domain 層的單元測試還能跑嗎？

**答**：**是**。Domain 層完全與 CUDA 無關。Application 層之 `sapl_pretrain_pipeline.compute_joint_loss` 在純 numpy 路徑下可用 toy-scale fixture 驗證輸出形狀與數值穩定性；真實 GPU 訓練之測試屬整合測試（`tests/integration/test_lightning_end_to_end.py`），可單獨在 4×H100 節點上 smoke 跑。

**附註**：UC-2 之 Scenario 1（≤ 700 H100h 完成 ≥ 1 epoch）顯然是整合測試，不在單元測試範圍。

### Q7：拔掉 wandb / 觀測層

**問**：若把所有 wandb logging 拔掉，Use Cases 還能執行嗎？

**答**：**是**。`usecase.grl_schedule_orchestrator` 與其他 6 個 pipeline 透過 `AbstractMetricLogger` 互動；可注入 `NullMetricLogger`（接收 metric 但不轉發），訓練流程正常運作。UC-8 之爆炸偵測與 GRL 衝突告警之邏輯（梯度 norm > 100× 移動平均、cosine < -0.5）屬 Domain / Application 層演算法，與 wandb 解耦 — wandb 僅作為告警事件的下游 sink（亦透過 `AbstractMetricLogger`）。

### Q8：拔掉 auth

**問**：若把使用者 auth 假設為「everyone is admin」，Use Cases 還能驗證嗎？

**答**：**是**（且本專案不涉及多使用者 auth）。SAPL-EEG 屬研究 pipeline，僅有單機 / 叢集執行；HuggingFace Hub upload 之 token 由環境變數注入，屬 Adapter 層 secret 管理，與 Domain / Application 解耦。

### Q9：拔掉 caching

**問**：若把所有 hash-based 去重快取（step8 §Risk R3 提及）移除（每次重算），系統還能正確（非高效）執行嗎？

**答**：**是**。去重快取是「資料同化階段避免 700 H100h 重跑」的效能優化，屬 Adapter 層 `adapter/webdataset_streamer.py` 之實作細節；移除後仍能正確完成 corpus unify，僅是重跑時間增加。Domain / Application 之邏輯不依賴 cache 存在。

### Q10：拔掉 i18n（多語言）

**問**：本專案的「多語言」屬「多語料覆蓋多語言文本」的研究內容（[[F22_LEM_Pretraining_Objective]] 之 EEG-文本對比），非系統 UI 之 i18n。若把多語言文本編碼器換為單英文編碼器，Domain 層需要改寫嗎？

**答**：**否**。`domain.metrics.bleu_1` 對任意 token 序列計算，與語言無關；`AbstractTextEncoder.encode` 之介面僅接收 `list[str]`、回傳 numpy 向量，內部是何種語言 backbone 由 Adapter 決定。研究價值會降低（單語編碼器無法支援多語料對比），但程式碼層級無需重寫。

---

## D3 — 自我掃描：未錨定論述

掃描 `step2_framework_survey.md` 與 `step2_architecture_layers.md` 之領域聲明（module 命名、衝突解決、Trade-offs），逐一檢查 L1 / L2 錨定：

| 段落 | 聲明（節錄） | 錨定狀態 |
|---|---|---|
| 衝突 1：spec ↔ impl 拆分 | `SAPLBackboneSpec` 含 `attention_kind="criss_cross"` | L1：[[P123_CBraMod]] + [[F26_LEM_Backbone_Architecture]] ✅ |
| 衝突 2：GRL `λ` 排程 | step 5000 時 λ ∈ [0.4, 0.6]（linear warmup） | L2：derived from [[P144_NeuroLM]] + step8 §Risk R1 ✅ |
| 衝突 3：`LightningModule` 委派 | `SAPLPretrainPipeline` 純 class 不繼承框架 | L2：derived from 洋蔥 reference + Lightning style guide ✅ |
| 衝突 4：MNE `Epochs` 為 fat entity | Adapter 對外回傳純 `EEGSegment` dataclass | L1：[[F20_LEM_Pretraining_Data_Engineering]] + 洋蔥 reference 之 MNE 範例 ✅ |
| 衝突 5：HF Tokenizer 邊界 | 凍結之多語言文本編碼器經 Adapter 提供 | L1：[[F22_LEM_Pretraining_Objective]]（contrastive 對齊）+ [[P80_AudioPaLM]]（詞表合併譜系） ✅ |
| Trade-off 1：不使用 HF Trainer | 為取得 callback 細粒度 | L2：derived from UC-8 + [[P144_NeuroLM]] 不穩定先例 ✅ |
| Trade-off 2：不用 Lightning-Hydra-template 全套 | 該範本最新 release 2023-09 | L0：基於 WebFetch 之事實，非領域聲明，無需 Knowledge 錨定 ✅ |
| Trade-off 3：MNE Adapter 轉換成本 | `np.copy()` 對 1.5M 樣本不可忽略 | L0：工程估算（基於 1.5M × 64 × 1024 × 4 bytes ≈ 400 GB 之直接算數），非領域聲明 ✅ |
| Trade-off 4：不採用 Braindecode 為 backbone | 規模 + criss-cross + rotary 組合無對應 | L1：[[P123_CBraMod]]（criss-cross 譜系）+ 框架調查事實 ✅ |

**結論**：Step 2 自我掃描通過，無 L1-missing 論述需要追加。已於 `_unsupported_claims.md` 末追加 Step 2 掃描備註。
