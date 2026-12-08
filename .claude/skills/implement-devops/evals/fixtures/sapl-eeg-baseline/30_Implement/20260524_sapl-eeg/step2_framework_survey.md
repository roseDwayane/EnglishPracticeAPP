# Step 2 — Framework Survey（框架調查）

> **上游來源**：`step0_three_dim_decomposition.md` 系統架構維度段 + `step1_user_stories.md`（8 個 Story / 4 個升級 UC）
> **查詢關鍵字**：`EEG / neural signal / BCI / brain`、`LLM / transformer / foundation model`、`audio / speech / forced-alignment`、`data pipeline / multi-corpus`
> **查詢日期**：2026-05-24
> **降級狀態**：否（fallback to first-principles — 不啟用）
> **產出語言**：繁體中文（Rule 6）

---

## 候選框架收斂

從 Step 0 §系統架構維度可萃取出三大技術子域，對應 `references/framework_signals.md` 中的：

| 子域 | 對應 keyword | 候選框架 |
|---|---|---|
| 預訓練骨幹（~150M Transformer、三損失聯合） | `LLM / transformer / foundation model` | HuggingFace `transformers`, PyTorch |
| EEG 訊號處理（resample、ICA、phoneme-onset 標註、subject-split） | `EEG / brain / BCI` | MNE-Python, Braindecode, MOABB |
| 訓練編排（4×H100、checkpoint、混合精度、AMP、DDP） | 隱含於骨幹層 | PyTorch Lightning |

去重後保留 **5 個候選**：PyTorch（張量基座）、HuggingFace `transformers`（模型 / Trainer 生態）、MNE-Python（EEG I/O + 前處理事實標準）、Braindecode（EEG 深度學習領域庫，銜接 MNE 與 PyTorch）、PyTorch Lightning（訓練編排與 reproducibility 規約）。

---

## 主要框架（Primary Framework）— PyTorch Lightning（搭配 HuggingFace transformers 與 Braindecode）

- **核心倉庫**：[github.com/Lightning-AI/pytorch-lightning](https://github.com/Lightning-AI/pytorch-lightning)（verified，最新版本 v2.6.4，2026-05-20；11,081 commits；CI 跨 Linux/macOS/Windows × CPU/GPU/TPU）
- **官方推薦目錄結構**：以 `LightningModule`（系統定義）與 `LightningDataModule`（資料規約）為兩大頂層抽象；社群事實標準範本為 `Lightning-AI/deep-learning-project-template` 與 `ashleve/lightning-hydra-template`，皆採 `configs/`（Hydra YAML）+ `src/{models,data,callbacks,utils}/` + `logs/` + `tests/` + `scripts/` 拓樸。
- **社群慣例分層**：「Model（純架構，如 `resnet18` / Transformer encoder）」與「System（`LightningModule`：定義訓練 step、optimizer、scheduler）」明確區隔；Hydra 為配置注入事實標準；DataModule 將「資料載入」獨立於「訓練系統」之外，恰可承接 SAPL-EEG 之「6 語料統一張量集 → 三損失預訓練」邊界。
- **與洋蔥架構之對應建議**：
  - **Domain**：純 dataclass 表示 `EEGSegmentSpec` / `SAPLBackboneSpec` / 三損失之純數學公式（`L_mask` / `L_subj_adv` / `L_text_cl`）
  - **Application**：`LightningModule` 的 `training_step` 邏輯封裝為 `usecase/sapl_train_pipeline.py`；`LightningDataModule` 對應 `usecase/corpus_unify_pipeline.py`（含抽象 `RawCorpusLoader` ABC）
  - **Adapter**：HuggingFace `Tokenizer` wrapper、MNE `read_raw_*` wrapper、Whisper-Forced-Aligner client、wandb logger、HF Hub checkpoint uploader
  - **Framework**：實作層之 `nn.Module` 子類（Spatio-Temporal Transformer impl）、`pl.Trainer` 呼叫、CUDA backend、Hydra config 載入器
- **選為 primary 之理由**：
  1. **活躍度**：v2.6.4（2026-05-20）發佈、800+ contributors、CI 跨三作業系統 — 12 個月內持續更新（驗證通過）
  2. **領域契合度**：SAPL-EEG 之三損失聯合預訓練（UC-2）+ GRL 排程穩定化（UC-8）需要「明確 training_step 鉤點 + callback 化 loss 監控告警」，這正是 Lightning 的核心優勢；裸 HF `Trainer` 雖也提供 callback，但 callback API 不如 Lightning 之「on_before_optimizer_step / on_train_batch_end」細粒度
  3. **成熟度**：屬「生產級」訓練編排器（非研究玩具）；社群已有大量「Lightning + Hydra + W&B + DDP」的可重現範本，直接對應 step8 §Risk R1（GRL 不穩定須監控）、R3（H100 預算限制需明確 checkpoint / resume）
  4. **與其他候選互補**：HuggingFace `transformers` 提供 backbone 模型族與 Tokenizer；Braindecode 提供 EEG-specific 模型族與 MNE adapter；Lightning 提供統一的 training/eval/ablation 編排層 — 三者非競爭、是組合關係

---

## 替代框架（Alternative Frameworks）

### Alt 1 — HuggingFace `transformers`

- **核心倉庫**：[github.com/huggingface/transformers](https://github.com/huggingface/transformers)（verified，v5.9.0，2026-05-20；22,910 commits；161k stars）
- **目錄結構**：`src/transformers/`（核心庫）、`docs/`、`examples/`、`tests/`、`scripts/`、`notebooks/`；採「single model file policy」— 每個模型之 forward pass 集中於單一 `modeling_<model>.py`
- **分層慣例**：「`PreTrainedModel` 子類 = 模型 spec + impl 合一」、「`Trainer` = 訓練編排 + framework loop 合一」、「`Dataset.from_*` = I/O + 資料規約合一」 — 對洋蔥架構而言屬「黑盒 + 多層糾纏」
- **與 primary 之差異**：HF 之「single model file」哲學優先於可讀性與貢獻便利，但這恰與洋蔥之「Domain spec ↔ Framework impl 分離」原則衝突；SAPL-EEG 採用 HF 作為 Adapter 與 Framework 層（透過 `transformers.PreTrainedTokenizer` 引用凍結之多語言文本編碼器 + `transformers` 之 GenerationMixin），但**不採用 `Trainer`**，改以 Lightning 之 `pl.Trainer` 取得更明確的層次邊界
- **選用範圍**：Adapter 層（`adapter/hf_tokenizer.py`、`adapter/hf_hub_uploader.py`）+ Framework 層（凍結之文本編碼器 backbone）

### Alt 2 — MNE-Python

- **核心倉庫**：[github.com/mne-tools/mne-python](https://github.com/mne-tools/mne-python)（verified，v1.12.1，2026-04-20；18,709 commits）
- **目錄結構**：`mne/`（核心庫）、`examples/`、`tutorials/`、`doc/`、`tools/`；專案層級無 cookiecutter，社群慣用「per-stage script + notebook」拓樸
- **分層慣例**：以 `mne.io.Raw` / `mne.Epochs` / `mne.Evoked` 三大資料容器貫穿整個前處理 → 分析 pipeline；附屬 `mne-bids-pipeline` 提供 BIDS 規範化批次處理範本
- **與 primary 之差異**：MNE 之 `Raw` / `Epochs` 同時承載「訊號資料 + metadata + 存取方法」（典型 fat-entity 反 pattern），不適合直接放入 Domain 層；但其 `read_raw_*` 與 `mne.preprocessing.ICA` API 為 EEG 前處理事實標準
- **選用範圍**：Adapter 層（`adapter/mne_loader.py`、`adapter/mne_ica_wrapper.py`、`adapter/mne_to_segment_converter.py`） — 將 `mne.Epochs` 轉換為純 dataclass `EEGSegment` 送入 Domain

### Alt 3 — Braindecode

- **核心倉庫**：[github.com/braindecode/braindecode](https://github.com/braindecode/braindecode)（verified，v1.5.1，2026-05-20；2,396 commits；65+ models / 700+ datasets via EEGDash / 80+ contributors）
- **目錄結構**：`braindecode/{models,augmentation,datasets,preprocessing,training}/`、`docs/`、`examples/`、`test/`、`scripts/`
- **分層慣例**：「以 PyTorch + skorch 為基底、Lightning-friendly API」— 提供 `WindowsDataset` 接 MNE、`EEGClassifier` 接 sklearn / Lightning；近期（2025）加入 BENDR、Patched Brain Transformer、SSTDPN、BrainModule 等 LEM-adjacent 模型
- **與 primary 之差異**：Braindecode 之 `WindowsDataset` 與 MNE 之 `Epochs` 同樣是「fat data container」；其 `EEGClassifier` 偏 sklearn 風格、適合小規模實驗，但 SAPL-EEG 4×H100 預訓練需要 Lightning 的 DDP / FSDP 編排能力
- **選用範圍**：Adapter 層（`adapter/braindecode_dataset_wrapper.py`） + 模型 baseline 來源（[[P135_LaBraM]] / [[P123_CBraMod]] / [[P114_BENDR]] 之社群實作）

### Alt 4 — PyTorch（純基座）

- **核心倉庫**：[github.com/pytorch/pytorch](https://github.com/pytorch/pytorch)（verified，持續活躍，主流 ML 生態事實基座）
- **目錄結構**：作為函式庫無強制專案結構；社群事實標準（如 `victoresque/pytorch-template`、Stanford CS230 範本）採 `data/` + `model/` + `experiments/` + `utils/` + `config/` 拓樸
- **分層慣例**：`nn.Module` 為模型唯一抽象；`Dataset` / `DataLoader` 為資料抽象；訓練 loop 由開發者手寫（容易 stack「framework + use case + domain」於同一檔案）
- **與 primary 之差異**：若僅用裸 PyTorch，「training_step / optimizer / scheduler / DDP / checkpoint」皆需自行實作，洋蔥邊界全靠開發者紀律維持 — 對 SAPL-EEG 4×H100 + 3 次運行嚴格預算之風險過高
- **選用範圍**：Framework 層（張量運算基座）；模型 `nn.Module` impl 之父類

---

## 衛星端覆寫機制

> 若 LargeEEGModel_UnifiedArch 需自訂候選框架（例如新增 `fairseq2` 或 `lightning-fabric` 取代部分 Lightning 角色），請於 `.claude/skills/implement-architect/references/framework_signals.local.md` 加入對應 `keyword → 框架列表`，本 skill 將優先讀取衛星 override，未命中時才退至 SCHOLAR baseline。

---

## 驗證 URL 清單

| # | URL | 已 WebFetch | 12-月活躍 | 結論 |
|---|-----|------------|-----------|------|
| 1 | https://github.com/Lightning-AI/pytorch-lightning | ✅ | ✅（v2.6.4 @ 2026-05-20） | primary |
| 2 | https://github.com/huggingface/transformers | ✅ | ✅（v5.9.0 @ 2026-05-20） | alt 1 |
| 3 | https://github.com/mne-tools/mne-python | ✅ | ✅（v1.12.1 @ 2026-04-20） | alt 2 |
| 4 | https://github.com/braindecode/braindecode | ✅ | ✅（v1.5.1 @ 2026-05-20） | alt 3 |
| 5 | https://github.com/ashleve/lightning-hydra-template | ✅ | ⚠️（最新 release 2023-09-01，但社群仍活躍 5.3k stars / 17 open PR） | 範本參考（非主程式碼依賴） |

**Reality check 通過率**：5/5 URL 皆通過 WebFetch；4/5 通過 12-月活躍（Lightning-Hydra-template 屬範本參考，非執行期依賴，可保留為「結構靈感來源」而非框架依賴）。
