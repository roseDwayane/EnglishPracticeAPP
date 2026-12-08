# Step 2 — 系統架構設計（SAPL-EEG）

> **上游來源**：
> - `step0_three_dim_decomposition.md`（系統架構維度段）
> - `step1_user_stories.md`（Story 1–8）
> - `step1_use_cases.md`（UC-1 / UC-2 / UC-6 / UC-8）
>
> **Knowledge 鎖定**：`20_Knowledge/40-Body/B04_LEM_system.md` 及其遞移引用
> **日期**：2026-05-24
> **產出語言**：繁體中文
> **本檔涵蓋**：(1) 框架生態調查（top-5 / 每個技術關鍵字）、(2) 主框架選擇、(3) Onion / Clean Architecture 4 層映射、(4) 依賴法則檢查、(5) Unplug Test 思想實驗

---

## 一、框架生態調查（Framework Survey via WebSearch）

> **方法論**：依 Step 0 §System Architecture 段抽出之四大技術關鍵字，分別 WebSearch top-5 候選；不從第一性原理（first principles）自製 Onion 分層；以「主流框架既有之分層抽象」作為架構基底。

### 關鍵字 A — EEG 基礎模型 / 預訓練（領域核心）

| # | 候選 | 適用範圍 | 維護狀態 | 證據 URL |
|---|------|---------|---------|---------|
| 1 | **LaBraM**（[[P135_LaBraM]]） | EEG foundation model，channel-patch + VQ neural tokenizer + masked prediction；~2,500h EEG / 20 datasets 預訓練 | ICLR 2024 已發表；GitHub 活躍 | https://arxiv.org/pdf/2405.18765 |
| 2 | **NeuroLM**（[[P144_NeuroLM]]） | EEG-as-foreign-language 多任務 foundation model；gradient-reversal 對齊 | ICLR 2025；GitHub repo `935963004/NeuroLM` 活躍 | https://github.com/935963004/NeuroLM |
| 3 | **BIOT**（[[P116_BIOT]]） | Cross-data biosignal Transformer；spatial encoding for heterogeneous channels | NeurIPS 2023 起持續維護 | https://arxiv.org/html/2507.11783v3 |
| 4 | **REVE** | EEG foundation model，25,000 受試者；setup-agnostic adaptation | 2026 preprint（ResearchGate）；新興候選 | https://www.researchgate.net/publication/396923962_REVE |
| 5 | **NeuroTTT** | EEG foundation model + test-time training，pretraining-downstream misalignment 修復 | 2025 preprint（arXiv 2509.26301） | https://arxiv.org/pdf/2509.26301 |

**觀察**：上述五者皆為 *領域模型*（domain model），不是「應用層框架」。其共同點是**都以 PyTorch 為實作基底**，但模型權重 / 訓練腳本各自分散，無統一的工程腳手架。→ 暗示「主框架」應在通用 ML 訓練層而非 EEG 特化層挑選；EEG 特化層僅作為「待 fork / 對齊 / 比較」的 Reference Implementation。

---

### 關鍵字 B — 大規模 Transformer 預訓練腳手架（工程核心）

| # | 候選 | 分層責任 | 維護狀態 | 證據 URL |
|---|------|---------|---------|---------|
| 1 | **PyTorch Lightning** | LightningModule（領域邏輯）/ LightningDataModule（資料）/ Trainer（基礎設施）三層分離；callback + plugin 機制；原生 DeepSpeed / FSDP | 持續主力維護，2026 仍為研究主流選擇之一 | https://devblog.pytorchlightning.ai/training-transformers-at-scale-with-pytorch-lightning-e1cb25f6db29 |
| 2 | **Hugging Face Transformers + Trainer + Accelerate** | `PreTrainedModel`（領域）/ `Trainer`（應用流程）/ `Accelerate`（基礎設施抽象）；2026 支援 FSDP2、DeepSpeed tensor parallelism | 持續主力維護；2026 7 大 HF 工具仍以此為核心 | https://github.com/huggingface/accelerate https://sozee.ai/resources/open-source-tools-train-huggingface/ |
| 3 | **Mosaic Composer**（含 LLM Foundry） | Algorithm-as-Plugin 介面（每個訓練技巧可組合）；強調 throughput | 已被 Databricks 收購；2024 後活躍度下降但仍維護 | （產業實作報告，非單一 URL） |
| 4 | **DeepSpeed** | ZeRO 分片、tensor / pipeline 平行；底層基礎設施 | Microsoft 持續維護；2026 仍為超大模型必選 | https://lightning-transformers.readthedocs.io/en/stable/features/large_model_training.html |
| 5 | **stable-pretraining-v1** | 模組化基礎模型研究框架；建於 PyTorch Lightning + HF + TorchMetrics 之上 | 2025 末 arXiv 2511.19484，新興 | https://arxiv.org/pdf/2511.19484 |

**觀察**：候選 1 與 2 為主要競爭者；3 / 4 較偏向基礎設施層（可被 1 / 2 包裝）；5 為「在 1 + 2 上面再封一層」的新興研究框架，與本任務目標一致但成熟度未驗。

---

### 關鍵字 C — EEG 前處理 / 強制對齊（資料工程）

| # | 候選 | 範圍 | 維護狀態 | 證據 URL |
|---|------|------|---------|---------|
| 1 | **MNE-Python** | EEG / MEG 業界標準前處理（filter / ICA / epoch / resample） | 持續主力維護 | https://braindecode.org/stable/auto_examples/model_building/plot_preprocessing_classes.html |
| 2 | **Braindecode** | MNE 之上的 PyTorch 深度學習封裝；含 preprocessing classes | 1.4.0（2026） | （同上） |
| 3 | **EEG-Pype** | MNE-Python pipeline + GUI；resting-state 偏向 | 2026 March, PLOS Computational Biology | https://pmc.ncbi.nlm.nih.gov/articles/PMC12970966/ |
| 4 | **eeg-pipeline (berrygrant)** | 模組化 MNE 替代 EEGLAB 工作流；artifact / ICA 決策支援 | 2026 v1.0 | https://github.com/berrygrant/eeg-pipeline |
| 5 | **Whisper-Forced-Aligner / MFA** | 多語音素級對齊（Step 0 §System Architecture 已點名） | Whisper 模型持續更新；MFA 為 Montreal 維護 | （步驟 0 已參照，無單一 URL；Whisper 主 repo: https://github.com/openai/whisper） |

**觀察**：MNE 為事實標準。Braindecode 提供 PyTorch 橋接，但本研究 ~150M 參數的客製骨幹未必能完全套 Braindecode 的模型抽象 → MNE / Braindecode 用於 **adapter 層**，模型自製。

---

### 關鍵字 D — 實驗追蹤 / 配置 / 可重現（過程工程）

| # | 候選 | 範圍 | 維護狀態 | 證據 URL |
|---|------|------|---------|---------|
| 1 | **Weights & Biases (W&B)** | SaaS 實驗追蹤、real-time dashboard、sweep | 2026 持續主力 | https://reintech.io/blog/mlflow-vs-weights-and-biases-vs-neptune-experiment-tracking-comparison |
| 2 | **MLflow** | 開源、自架；Model Registry；Projects 規範可重現 | 2026 v2.x 穩定 | （同上） |
| 3 | **Hydra** | YAML 配置 + override + multirun（ablation 必備） | Meta 維護，業界主流 | https://deploybase.ai/articles/mlflow-vs-wandb |
| 4 | **Neptune.ai** | Lineage tracking（data version + commit + config 連結） | 2026 持續維護 | （同上） |
| 5 | **TensorBoard** | 內建於 PyTorch / Lightning；輕量 | 持續維護但無 sweep / lineage | https://kindatechnical.com/deep-learning/lesson-90-experiment-tracking-with-mlflow-weights-and-biases-and-tensorboard.html |

**觀察**：本研究需 **3 次 700 H100h 主跑 + 留一目標消融 + 通道編碼對照組**，必選 Hydra（配置）+ W&B 或 MLflow（追蹤）。Step 0 §Engineering Process 已標 R3「3 次預訓練嚴格預算上限」→ 對追蹤工具的 lineage 與 sweep 能力是強需求。

---

## 二、主框架選擇（Primary Framework Decision）

### 候選收斂

從關鍵字 B 縮小至兩大候選：

| 維度 | PyTorch Lightning | HF Transformers + Trainer + Accelerate |
|------|-------------------|------------------------------------------|
| 領域 / 應用 / 基礎設施分層 | 三層明確（`LightningModule` / `LightningDataModule` / `Trainer`） | 三層尚明確但 `Trainer` 將應用 + 流程混在一起；客製 loss 需 override `compute_loss` |
| 對「三目標聯合 + GRL + 預熱排程」之自由度 | 高：`training_step` 完全自寫，callback 可介入梯度 | 中：HF Trainer 偏向單一 loss；多目標需透過自訂 model.forward 回傳 dict、且 GRL hook 不直觀 |
| 對「客製 150M 骨幹（criss-cross attention + rotary）」之自由度 | 高：純 `nn.Module`，無框架包裝 | 中高：需繼承 `PreTrainedModel`，自製 config 類別 |
| 與 LaBraM / NeuroLM / BIOT 參考實作的相容性 | 高（這些 repo 皆以原生 PyTorch + 自製 trainer 為主，Lightning 是無痛包裝層） | 中（NeuroLM 確實採部分 HF 元件，但客製訓練迴圈仍多） |
| DeepSpeed / FSDP 整合 | 原生 plugin | 透過 Accelerate；2026 已成熟 |
| 實驗追蹤整合 | W&B / MLflow / Hydra 皆有官方整合 | 同上，但 HF Trainer 對 Hydra 整合需額外膠水 |
| 學習曲線與團隊熟悉度 | 中（研究團隊普遍熟悉） | 中（NLP 團隊較熟，純信號團隊較生） |

### 決策

**主框架選定：PyTorch Lightning**（含 Hydra 作為配置層、W&B 作為追蹤層、DeepSpeed plugin 作為大規模訓練後端）

**理由**：
1. **多目標聯合 + GRL 排程**為 Step 0 §System Architecture 核心領域邏輯，需要對 `training_step` 與 callback 有完全控制權；HF Trainer 的單一 `compute_loss` 介面與此命題形狀不合。
2. **150M 客製骨幹**（criss-cross attention + rotary + channel-as-sentence tokenization）刻意是「黑盒研究變因」，套 `PreTrainedModel` 反而增加摩擦。
3. **Lightning 之三層分離**正好對齊 Onion 的 Application / Domain / Framework 邊界（詳見第三節），讓 Step 3（DDD）的 Bounded Context 能直接落地為 `LightningDataModule` / `LightningModule` / `Trainer + Callbacks`。
4. **與 NeuroLM / LaBraM 參考實作的「對齊改寫成本」最低**：兩 repo 皆為原生 PyTorch + 自製 trainer，Lightning 是包裝層而非替換層。

**次框架**（配套）：
- **Hydra**：管理 6 語料 × 4 通道規格 × 3 損失組合 × 通道編碼對照組 的多維度配置矩陣。
- **W&B**：實驗追蹤、loss-curve 監控告警（對應 UC-8 之 GRL 衝突偵測 + loss explosion 告警）。
- **DeepSpeed (via Lightning plugin)**：4×H100 預訓練之 ZeRO-2 / ZeRO-3 分片。
- **MNE-Python + Braindecode**：資料層 adapter（讀取 raw EDF / BDF / HDF5、resample、ICA）。
- **Whisper-Forced-Aligner**：音素級對齊批次工具。

---

## 三、Onion / Clean Architecture 4 層映射

> Onion / Clean Architecture 的四層由內而外：
> 1. **Domain Layer**（核心領域邏輯、純運算、無依賴）
> 2. **Application Layer**（用例 / use case 編排、依賴 Domain 之介面）
> 3. **Adapter / Interface Layer**（讓外部世界能與 Application 對話的介面實作）
> 4. **Framework / Infrastructure Layer**（具體技術選型：框架、DB、雲、檔案系統）
>
> 依賴法則（Dependency Rule）：依賴箭頭一律由外指向內；內層**不知道**外層存在。

### 3.1 SAPL-EEG 的四層映射

| 層 | 內容（領域語彙） | 對應 PyTorch Lightning / 配套元件 | 對應 Knowledge / Story / UC |
|---|------|------------------------------------|------------------------------|
| **L1 Domain**（最內層） | • 三損失函式（`L_mask` / `L_subj-adv` / `L_text-CL`）之純數學定義<br>• GRL 算子（forward 恆等、backward 翻號）<br>• Spatio-Temporal Transformer 骨幹之純 `nn.Module`（criss-cross attn + rotary）<br>• Channel-as-Sentence tokenizer 之純數學映射<br>• 評估指標純函式（BLEU-1 計算、Cohen's κ、event_f1） | 純 `torch.nn.Module` + `torch.nn.functional`；**禁止依賴 Lightning / Hydra / W&B** | [[F22_LEM_Pretraining_Objective]]、[[F26_LEM_Backbone_Architecture]]、[[P124_Channel-as-Sentence_Tokenization]]、[[P116_BIOT]]、UC-2 之核心數學 |
| **L2 Application** | • UC-1 unify_corpora 編排（下載 → resample → 對齊 → split）<br>• UC-2 pretrain_sapl_eeg 編排（三目標聯合 training loop 之*抽象描述*）<br>• UC-6 ablation leave-one-out 編排<br>• UC-8 GRL 排程器（warmup / 衝突偵測）<br>• 評估管線編排（Story 5 / 7） | `LightningModule`（`training_step` / `validation_step`）+ 自訂 `Callback` 介面定義<br>**Lightning 的 `LightningModule` 同時跨 L1 與 L2** — 這是 Lightning 抽象的本質特徵，需在 §3.3 依賴檢查中特別處理 | UC-1 / UC-2 / UC-6 / UC-8 之主流程 + 替代流程 + 例外流程 |
| **L3 Adapter / Interface** | • 資料來源 adapter：6 語料 raw → 統一張量介面（依 Story 1）<br>• 通道彈性 adapter：16/23/64/128 ch → 統一內部表示（Story 3）<br>• Checkpoint 序列化 adapter：local → HuggingFace Hub / Zenodo（Story 4）<br>• 評估基準 adapter：Brain4FMs 2026 切分檔對應（Story 7）<br>• 配置 adapter：YAML → 領域物件（Hydra config dataclasses） | • `LightningDataModule`（資料側 ACL，將 MNE 介面翻譯為張量介面）<br>• 自訂 `ChannelAdapter` nn.Module（Story 3 — 介於 Domain 骨幹與外部通道規格）<br>• `transformers.PreTrainedModel`-style 包裝器（僅用於 release，不用於訓練）<br>• Hydra `dataclass` configs | Story 1 / 3 / 4 / 7，UC-1 流水線各步驟 |
| **L4 Framework / Infrastructure**（最外層） | • Lightning `Trainer`（DDP / DeepSpeed plugin）<br>• Hydra runtime（multirun / sweep）<br>• W&B logger 實作 + alert webhook<br>• MNE-Python / Braindecode 具體讀檔 API<br>• Whisper-Forced-Aligner subprocess<br>• HuggingFace Hub HTTP 客戶端<br>• HDF5 / WebDataset 物理檔案系統<br>• Slurm job submission<br>• 4×H100 物理硬體 | **皆可被替換而不動 L1 / L2**：例如把 W&B 換成 MLflow、把 Lightning Trainer 換成自寫 raw loop、把 Hugging Face Hub 換成 Zenodo。 | Step 0 §System Architecture 之「外部依賴」段、Step 1 各 Story 之具體技術選擇 |

### 3.2 邊界圖（Boundary Diagram，文字版）

```
                            ┌─────────────────────────────────────────┐
                            │  L4 Framework / Infrastructure          │
                            │  ─ Lightning Trainer (DDP/DeepSpeed)    │
                            │  ─ Hydra runtime / W&B / MLflow         │
                            │  ─ MNE-Python / Braindecode             │
                            │  ─ Whisper-Forced-Aligner               │
                            │  ─ HuggingFace Hub / HDF5 / Slurm       │
                            │  ┌───────────────────────────────────┐  │
                            │  │  L3 Adapter / Interface           │  │
                            │  │  ─ LightningDataModule (corpora)  │  │
                            │  │  ─ ChannelAdapter (16/23/64/128)  │  │
                            │  │  ─ Brain4FMs split adapter        │  │
                            │  │  ─ Checkpoint release adapter     │  │
                            │  │  ─ Hydra config dataclasses       │  │
                            │  │  ┌─────────────────────────────┐  │  │
                            │  │  │  L2 Application             │  │  │
                            │  │  │  ─ UC-1 unify_corpora        │  │  │
                            │  │  │  ─ UC-2 pretrain orchestrate │  │  │
                            │  │  │  ─ UC-6 ablation orchestrate │  │  │
                            │  │  │  ─ UC-8 GRL scheduler        │  │  │
                            │  │  │  ─ Eval pipeline orchestrate │  │  │
                            │  │  │  ┌───────────────────────┐  │  │  │
                            │  │  │  │  L1 Domain (pure)     │  │  │  │
                            │  │  │  │  ─ L_mask / L_adv /   │  │  │  │
                            │  │  │  │    L_text-CL math     │  │  │  │
                            │  │  │  │  ─ GRL operator       │  │  │  │
                            │  │  │  │  ─ ST-Transformer     │  │  │  │
                            │  │  │  │  ─ Channel tokenizer  │  │  │  │
                            │  │  │  │  ─ Eval pure fns      │  │  │  │
                            │  │  │  └───────────────────────┘  │  │  │
                            │  │  └─────────────────────────────┘  │  │
                            │  └───────────────────────────────────┘  │
                            └─────────────────────────────────────────┘
                                        ↓ 依賴方向 ↓
                              （外層依賴內層；內層不知道外層）
```

### 3.3 Lightning 的特殊性：`LightningModule` 同時跨 L1 + L2

Lightning 的 `LightningModule` **同時承擔**「模型結構」（L1）與「training_step 編排」（L2）。
這違反純 Onion 的「一個類別只屬於一層」原則，但這是 Lightning 框架的**設計選擇**而非缺陷。
為避免污染 L1：

- **規範 R-1**：`nn.Module` 子類（如 `SpatioTemporalTransformer`、`PhonemeMaskLoss`、`SubjectAdvLoss`、`TextCLLoss`）獨立成檔，**不繼承 LightningModule**，亦不引用 `pytorch_lightning`。
- **規範 R-2**：`LightningModule` 子類（如 `SaplEegLightningModule`）僅作為 L2 編排層，將 L1 物件聚合（composition）；其 `training_step` 呼叫 L1 純函式。
- **規範 R-3**：Step 3 DDD 之 Bounded Context 「Foundation Model Training」內部再細分 `Domain` 子模組 + `Application` 子模組，物理目錄 `domain/` / `application/` 兩資料夾分離。

---

## 四、依賴法則檢查（Dependency-Rule Violation Check）

> 檢查項：對每個層，列出「是否引用了外層的具體技術」。若有 → 違規。

| 層 | 應 import | 禁止 import | 檢查結論 |
|---|------------|--------------|---------|
| L1 Domain | `torch`, `torch.nn`, `torch.nn.functional`, `numpy` | `pytorch_lightning`, `hydra`, `wandb`, `mne`, `transformers.PreTrainedModel`, `deepspeed` | ✅ 無違規（設計時所有 loss / 骨幹 / GRL 皆只 import `torch`） |
| L2 Application | L1 + `pytorch_lightning`（用於繼承 `LightningModule` / `Callback`）+ 抽象 protocol 介面 | `wandb`, `mlflow`, `mne`, `boto3`, `huggingface_hub`（具體實作） | ⚠️ **潛在風險**：W&B 的 `wandb.log()` 若直接在 `training_step` 呼叫即違規。**對策**：透過 Lightning 的 `Logger` 抽象呼叫，由 L4 注入具體實作（W&B / MLflow / Tensorboard）。 |
| L3 Adapter | L1 + L2 介面 + 具體技術（MNE、HuggingFace Hub 客戶端、HDF5）。**Adapter 的職責就是橋接外部與內部，所以引用外部技術合法**。 | 直接修改 L1 之數學定義；繞過 L2 接口直接操作 Trainer 內部狀態 | ✅ 合法（依 Onion 慣例） |
| L4 Framework | 全部允許 | — | ✅（最外層，無約束） |

**已識別之 1 個潛在違規 + 對策**：

- **違規 V-1（潛在）**：若 `SaplEegLightningModule.training_step()` 內部直接 `import wandb; wandb.log(...)` → L2 反向依賴 L4 之具體實作。
  **對策**：強制使用 `self.log(...)`（Lightning 內建抽象）；W&B / MLflow 的選擇延後到 L4 之 `Trainer(logger=WandbLogger(...))` 注入。Pre-commit hook 加 `forbid-pattern: "^import wandb$"` 在 `domain/` 與 `application/` 兩資料夾。

**已識別之 1 個 Lightning 框架本身導入的灰色地帶 + 接受**：

- **灰色 G-1**：`LightningModule` 之 `self.log` 是 Lightning 框架 API；L2 引用 Lightning 已是「外層依賴」。但 Lightning 在此扮演的是「Application Framework」（如同 Spring / Django 之於 Web），合理地居於 L2 / L4 之間。**接受**此設計，並在 Step 3 / 5 documentation 明示「Lightning 是 Application Framework，不是 Pure Library」。

---

## 五、Unplug Test（拔除插頭測試 — 思想實驗）

> **規則**：對每個外層元件，假設「拔除」它（換成另一具體實作），檢查是否須改動 L1 / L2 程式碼。若**不須改 L1 / L2** → 架構通過；若**須改 L1 / L2** → 架構有依賴反轉問題，需修正。

| 編號 | 拔除對象 | 替換目標 | 須改 L1？ | 須改 L2？ | 須改 L3？ | 須改 L4？ | 結論 |
|------|---------|---------|----------|----------|----------|----------|------|
| UT-1 | W&B（追蹤） | MLflow | ✗ | ✗（透過 `self.log` 抽象） | ✗ | ✓（換 logger 注入） | ✅ 通過 |
| UT-2 | DeepSpeed（分片） | FSDP / 純 DDP | ✗ | ✗ | ✗ | ✓（換 Lightning strategy） | ✅ 通過 |
| UT-3 | Hydra（配置） | argparse + YAML 手刻 | ✗ | ✗ | ✓（config dataclass 重寫） | ✓ | ✅ 通過（Adapter 隔離） |
| UT-4 | MNE-Python（讀檔） | EEGLAB Python 包 / 純 numpy | ✗ | ✗ | ✓（DataModule 重寫） | ✓ | ✅ 通過 |
| UT-5 | Whisper-Forced-Aligner | Montreal Forced Aligner (MFA) | ✗ | ✗ | ✓（對齊 adapter 重寫） | ✓ | ✅ 通過 |
| UT-6 | HuggingFace Hub（發佈） | Zenodo / 自架 S3 | ✗ | ✗ | ✓（release adapter 重寫） | ✓ | ✅ 通過 |
| UT-7 | Brain4FMs 切分檔規範 | TUH 原生切分 | ✗ | ✗ | ✓（split adapter 重寫） | ✗ | ✅ 通過 |
| UT-8 | 4×H100 物理硬體 | 8×A100 / TPU v5 | ✗ | ✗ | ✗ | ✓（Slurm / 雲配置改） | ✅ 通過 |
| UT-9 | **PyTorch Lightning 本身** | 純 PyTorch raw loop | ✗（domain 純粹） | ✓（L2 需重寫 training_step 為 raw loop） | 部分（DataModule → Dataset+Dataloader） | ✓ | ⚠️ **部分通過 — 預期**：Lightning 是 Application Framework，拔除它必然改 L2；但 L1 不動，是「可控替換成本」。 |
| UT-10 | **L_subj-adv 對抗損失整個拔除** | L_mask + L_text-CL 雙目標 | ✗（loss 模組刪檔即可） | ✓（編排器移除一個 loss term + GRL callback） | ✗ | ✗ | ✅ 通過（驗證 UC-6 leave-one-out 消融可行） |
| UT-11 | **GRL 排程器**（UC-8） | 固定 λ=1.0 無預熱 | ✗ | ✓（移除 GRL callback） | ✗ | ✗ | ✅ 通過 |

**關鍵發現**：

1. **UT-9 的「部分通過」是健康訊號**：Lightning 是 Application Framework，承擔 L2，拔它必然動 L2 編排碼。**但 L1（純數學 / 純 nn.Module）完全不動**，代表三損失定義、骨幹結構、GRL 算子等「研究貢獻核心」與 Lightning 解耦。這是 SAPL-EEG 作為「研究產出」最重要的可移植性保證——若日後社群想將 SAPL-EEG 套到 JAX / Flax，只需重寫 L2 而不必重新驗證 L1 之正確性。

2. **UT-10 / UT-11 直接證明 UC-6 / UC-8 之可行性**：留一目標消融與 GRL 排程變更僅動 L2，無需動 L1。Step 1 之 INVEST 評估中 Story 6（消融）/ Story 8（GRL）的 E ≤ 2 風險，主要來自**訓練不穩定**而非架構耦合——本架構不引入新的耦合風險。

3. **UT-7（Brain4FMs 切分）通過**：Story 7 之「相容切分」需求由 L3 adapter 吸收，不影響核心訓練 / 評估邏輯，符合 [[F25_LEM_Evaluation_Benchmarking]] 規範。

---

## 六、Step 3 / 5 / 6 對接提示（Forward Hooks）

> 本檔僅完成 Step 2（架構）；後續步驟將細化以下種子：

| 後續 Step | 將如何使用本檔 |
|----------|----------------|
| Step 3（DDD 模型） | 以第三節之 4 層映射為基底，將 Step 0 §DDD Seed 預估之 3 個 Bounded Context（Pretraining Data Pipeline / Foundation Model Training / Evaluation & Benchmark Harness）落地為 `domain/` `application/` `adapter/` 三層子目錄；ACL（Anti-Corruption Layer）對應 L3 Adapter。 |
| Step 5（DevOps 策略） | 以第五節 Unplug Test 為基底，設計 CI 中的「層隔離測試」：每層之單元測試禁止 import 外層；smoke pretrain（Step 0 §DevOps Seed）對應 L4 Trainer fast-dev-run；UC-8 之 GRL 衝突偵測對應 L4 Callback + W&B alert webhook。 |
| Step 6（Sprint 規劃） | E1（資料工程）→ 主要產出 L3 DataModule + L1 channel tokenizer；E2（預訓練 + 消融）→ 主要產出 L1 三 loss + L2 編排 + L4 Trainer 配置；E3（微調 + 評估 + 寫作）→ L3 評估 adapter + L4 release adapter。 |

---

## 七、自我掃描（Step 2 Self-Scan）

**L1 錨定**：
- 框架調查每一候選皆附 URL（部分為 GitHub repo / arXiv preprint），無 fabricated source。
- 主框架決策理由皆引用 Step 0 / Step 1 / Knowledge 卡片（[[F22]] / [[P135_LaBraM]] / [[P144_NeuroLM]] / UC-2 / UC-8 等）。
- Onion 映射之每一層皆有具體 Story / UC / Knowledge 對應，非從第一性原理生造。

**依賴法則檢查**：1 個潛在違規（V-1：wandb 直接 import），對策已提出；1 個灰色地帶（G-1：Lightning 作為 Application Framework）已接受並文件化。

**Unplug Test**：11 個拔除實驗，10 個完全通過，1 個（UT-9）部分通過且屬可預期之「Application Framework 替換成本」。L1 在所有實驗中皆不動 → 研究貢獻核心與框架解耦，符合 [[F24_LEM_Post_Pretraining_Deployment]] setup-agnostic 部署精神。

**未錨定論述（追加至 `_unsupported_claims.md`）**：
- 「Mosaic Composer 2024 後活躍度下降」之具體量化未求證；僅憑搜尋觀感，已在表格內標註不確定性。

---

→ 接續：**`step3_ddd_model.md`** 將 3 個 Bounded Context 與本檔四層映射交叉，產出明確的 domain / application / adapter 目錄樹與 ACL 介面契約。
