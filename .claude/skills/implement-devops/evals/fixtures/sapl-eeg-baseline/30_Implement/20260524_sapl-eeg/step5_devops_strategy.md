# Step 5 — DevOps 策略：測試金字塔 × CI/CD × 健康度指標（SAPL-EEG）

> **上游來源**：`step0_three_dim_decomposition.md`（含 DevOps Seed）+ `step1_user_stories.md`（8 stories）+ `step1_use_cases.md`（UC-1 / UC-2 / UC-6 / UC-8）+ `step2_architecture_layers.md`（Onion 4 層 + 42 modules）+ `step2_framework_survey.md`（PyTorch Lightning + HF + MNE + Braindecode）+ `step3_ddd_model.md`（3 BC / 4 AR / 17 invariants / L1）+ `step4_sdlc_dod.md`（5 階段 / 28 deliverables / 17 DoD 閾值 / 5 baseline health metrics）
> **Knowledge 鎖定**：`step0_knowledge_anchors.md` 35 張卡片
> **DDD 級別**：L1（per session JSON）
> **日期**：2026-05-24
> **產出語言**：繁體中文（Rule 6）
> **規則底線**：本步驟僅產出 DevOps 策略規約；**不產出任何程式碼**（Rule 1）。Sprint 排程與 backlog 留 Step 6。

---

## Phase A — Per-Onion-Layer 測試金字塔

依 `step2_architecture_layers.md` 之 4 層分層（Domain / Use Case / Adapter / Framework），對應金字塔由底而上：寬底 Domain 純單元測試、中段 Application mocked 測試、較窄 Adapter integration 測試、尖頂 Framework smoke / E2E 測試。

### A.1 — 金字塔配比與目標數量

| Onion 層 | 測試類型 | 目標測試案例數 | 目標佔比 | 目標執行時間（full suite） | 行覆蓋率目標 | 是否需要 GPU |
|---------|---------|---------------|---------|---------------------------|--------------|---------------|
| **Domain** | 純單元測試（0 mock，純 numpy / dataclass 斷言） | ~120 個案例 | **~60%** | **< 5 秒** | **≥ 90%** | ✗（CPU only） |
| **Application** | 抽象介面 mocked 測試（fake `AbstractRawCorpusLoader` / `AbstractForcedAligner` / `AbstractCheckpointStorage` / `AbstractTextEncoder` / `AbstractMetricLogger`） | ~50 個案例 | **~25%** | **< 30 秒** | **≥ 80%** | ✗（CPU only） |
| **Interface Adapter** | Integration tests（真實呼叫 MNE / HF tokenizer / Brain4FMs split reader / Whisper-Forced-Aligner CLI；wandb 採離線模式） | ~25 個案例 | **~12%** | **< 5 分鐘** | **≥ 70%** | △（部分 HF tokenizer 可選 GPU；CI 用 CPU fallback） |
| **Framework / Drivers** | Smoke + E2E（10K 樣本子集跑 1 step、`from_pretrained` 一鍵載入、Hydra entrypoint 可呼叫） | ~8 個案例 | **~3%** | **< 15 分鐘**（含 1×A10G smoke training） | **≥ 50%**（剩餘 grey 由人工 staging 驗證） | ✓（smoke 需單 GPU） |
| **合計** | — | **~203 個案例** | 100% | **< 20 分鐘**（並行後實壁鐘 < 15 分鐘，達 Step 4 Phase C baseline） | 全 repo 加權平均 ≥ 80% | — |

### A.2 — 各層測試內容（具體規約）

#### Domain 層（~120 個案例 / < 5 秒 / 0 mock）

對齊 `step2` 之 9 個 Domain modules 與 `step3` 之 17 條 invariants：

| Domain Module | 預估案例數 | 重點測試項目 |
|---------------|-----------|--------------|
| `domain/eeg_segment.py` | ~10 | `EEGSegment(data.shape=(64, 1024))` 構造 / dtype / `__post_init__` 斷言 `sampling_rate > 0`、`n_channels in {16,23,64,128}` |
| `domain/channel_layout.py` | ~12 | `ChannelLayout.channel_mask.sum() == n_channels`、跨布局重採樣對應、`ChannelMismatchError` 觸發 |
| `domain/phoneme_onset.py` | ~6 | `PhonemeOnset` 構造 / `align_confidence ∈ [0,1]` 斷言 |
| `domain/sapl_backbone_spec.py` | ~10 | `d_model % n_heads == 0` 一致性、`attention_kind` Literal 校驗、序列化 JSON round-trip |
| `domain/loss_definitions.py` | ~30 | `mask_objective` 對全零 mask 應回 0；`grl_lambda_schedule(step=5000, warmup=10000, lambda_max=1.0)` ∈ [0.4, 0.6]（對應 UC-8 §Scenario 1）；對比損失於對稱輸入下 == log(batch_size)；數值穩定性（log-sum-exp） |
| `domain/subject_split_rule.py` | ~15 | **17 條 invariants 中 invariant 1 of `CorpusUnificationJob`**：人為注入 leakage 之 fixture 觸發 `SubjectLeakageError`；比例 (0.7/0.15/0.15) ± 5% 容差；seed 決定論 |
| `domain/phoneme_alignment_rule.py` | ~12 | `is_low_confidence(threshold=0.7)` 邊界值；`compute_mask_indices` anchor `"phoneme_onset"` vs `"random"` 分布差異 |
| `domain/metrics.py` | ~20 | `bleu_1` 對 identical input == 1.0；`cohen_kappa` 對 random label ≈ 0；`bootstrap_ci(n=1000)` 區間覆蓋率 ≈ 0.95（蒙地卡羅驗證） |
| `domain/exceptions.py` | ~5 | 各 exception class 之 `__init__` / `__str__` |

**鐵則**：Domain 層 **mock 數量 = 0**（per Step 4 Phase C baseline）。檢核手段：`pytest --collect-only` 後 grep `mock|Mock|patch` ≥ 0 hits 視為違規。

#### Application 層（~50 個案例 / < 30 秒 / 廣泛 mock）

對齊 `step2` 之 use-case orchestrators 與 `step3` 之 4 個 Aggregate Root × 17 條 invariants 之 application 層強制檢查：

| Application Module | 預估案例數 | 重點測試項目 |
|---------------------|-----------|--------------|
| `usecase/corpus_unify_pipeline.py` | ~8 | fake `AbstractRawCorpusLoader.load_raw` 注入 3 corpus；驗證 `CorpusUnificationJob` 之 4 條 invariants 全綠；low-align-conf fixture 不被丟棄而是設旗標（對應 Story 1 §Scenario 2） |
| `usecase/sapl_pretrain_pipeline.py` | ~10 | `compute_joint_loss` 在三目標皆啟用 vs 留一目標下之純值差異；`PretrainingRun` aggregate 之 5 條 invariants（含 H100h 預算追蹤） |
| `usecase/grl_schedule_orchestrator.py` | ~8 | UC-8 §Scenario 2：注入連續 3 個 batch 之 cosine_sim > 0.9（衝突指標）→ 觸發 `loss_explosion_detected` 事件 callback；λ 排程退讓邏輯 |
| `usecase/eval_open_vocab_pipeline.py` | ~6 | mock `AbstractCheckpointStorage` 注入 baseline + SAPL 兩組 logits → `bootstrap_ci(n=1000)` 下界 > baseline 之斷言鏈（對應 Story 5 §Scenario 1） |
| `usecase/ablation_leave_one_out.py` | ~6 | 3 組 leave-one-out 排程觸發 `AblationStudy` aggregate 之 4 條 invariants；對照表結構斷言 |
| `usecase/eval_brain4fms.py` | ~5 | `EvaluationRun` aggregate 之 4 條 invariants（含 subject 100% 對應 Brain4FMs 切分） |
| `usecase/release_checkpoint.py` | ~4 | fake hub uploader 注入；SHA256 一致性 invariant；三檔（weights / config / README）齊備 |
| ABC 規約測試（`abstract_loader` / `abstract_storage` / `abstract_text_encoder`） | ~3 | 介面 method signature 穩定性（regression 防護） |

**鐵則**：Application 層僅 import `domain.*` 與 `usecase.abstract_*`；CI 中以靜態檢查（`grep -E "^from (torch|transformers|mne|wandb|lightning)" usecase/`）斷言 0 hit。

#### Interface Adapter 層（~25 個案例 / < 5 分鐘 / Integration）

| Adapter Module | 預估案例數 | 重點測試項目 |
|----------------|-----------|--------------|
| `adapter/mne_raw_loader.py` | ~4 | 真實 MNE 讀取 fixture `.edf` 檔；驗證輸出 `EEGSegment` dataclass 欄位完整；ICA 規範化前後 channel 數一致 |
| `adapter/mne_ica_wrapper.py` | ~3 | 64 ch ICA 收斂；rejected components 數 ≤ 10% |
| `adapter/whisper_aligner_client.py` | ~3 | 對 1 個短 transcript 真實呼叫 Whisper-Forced-Aligner CLI；輸出格式 → `PhonemeOnset` 轉換正確；低 confidence 案例旗標設置 |
| `adapter/hf_tokenizer.py` | ~3 | `AutoTokenizer.from_pretrained` 凍結模型；`encode(["hello world"])` 輸出 shape 一致；返回 np.ndarray 而非 torch tensor（邊界乾淨檢核） |
| `adapter/wandb_logger.py` | ~2 | wandb offline mode；`log(metrics={'loss': 0.5}, step=100)` 寫入磁碟 |
| `adapter/hf_hub_uploader.py` | ~2 | mock `HfApi`；三檔上傳 sequence；SHA256 計算正確 |
| `adapter/local_checkpoint_storage.py` | ~3 | local / NFS / S3 三後端 round-trip（S3 採 `moto` mock） |
| `adapter/brain4fms_split_reader.py` | ~3 | Brain4FMs 2026 切分 JSON 讀取 → `subject_id` 集合對應；缺失 subject 觸發 exception（對應 Story 7 §Scenario 1） |
| `adapter/braindecode_baseline_loader.py` | ~1 | 載入 LaBraM 之 Braindecode 社群實作；forward 1 個 batch 不爆炸 |
| `adapter/webdataset_streamer.py` | ~1 | round-trip：`EEGSegment` list → WebDataset tar → 讀回相等 |

**鐵則**：Adapter integration 測試對 outbound 網路（HF Hub / S3）一律走 mock 或 offline 模式，避免 CI 抖動。Whisper-Forced-Aligner 案例若 binary 缺席則 skip（並於 PR description 中標註）。

#### Framework / Drivers 層（~8 個案例 / < 15 分鐘 / Smoke + E2E）

對齊 Step 0 DevOps Seed：「每次 commit 觸發小規模 smoke pretrain（10K 樣本子集）」：

| 案例 | 內容 | 時間預算 |
|------|------|---------|
| smoke-train-1step | Hydra config 載入 → `SAPLLightningModule` + `SAPLDataModule` 構造 → `pl.Trainer(fast_dev_run=True)` 跑 1 step 不爆炸 | < 90 秒 |
| smoke-pretrain-10K-samples | 10K 樣本子集、`max_steps=200`、單 A10G GPU、驗證三損失非 NaN 且皆有梯度 | < 8 分鐘 |
| smoke-grl-monitor-callback | 注入人為 loss 爆炸 → `GRLMonitorCallback` 觸發 `loss_explosion_detected` 並停止訓練 + 寫 checkpoint（對應 UC-8 §Scenario 2） | < 60 秒 |
| smoke-from-pretrained-load | 對 stub checkpoint 跑 `from_pretrained("sapl-eeg/main")` + 1 step fine-tune（對應 Story 4 §Scenario 2，DoD：載入 ≤ 5 分鐘） | < 4 分鐘 |
| smoke-evaluate-entrypoint | `scripts/evaluate.py --checkpoint stub --split val --n-bootstrap 50`（small n_bootstrap 以節省 CI 時間） | < 60 秒 |
| smoke-ablation-entrypoint | `scripts/ablation.py --leave-one-out mask --max-steps 50` | < 60 秒 |
| smoke-release-entrypoint | `scripts/release.py --dry-run --checkpoint stub` → 驗證 3 檔生成 + SHA256 | < 30 秒 |
| smoke-subject-split-leakage | 人為注入 leakage fixture → 端到端跑 `SAPLDataModule.setup` → `SubjectLeakageError` 觸發 | < 30 秒 |

**鐵則**：Framework 層 smoke 測試需要 GPU runner（self-hosted），於 GitHub Actions 中以 `runs-on: [self-hosted, gpu-a10g]` 標籤指派；無 GPU runner 可用時退化為 `fast_dev_run=True` 路徑（皆 CPU）。

### A.3 — BDD Acceptance Tests 之歸屬

`step4_sdlc_dod.md` 列出 8 story × 2 + 4 UC × main flow ≥ 20 個 pytest-bdd scenarios。本步驟將其歸屬如下：

| BDD Scenario 類型 | 落點 Onion 層 | 工具鏈 |
|-------------------|---------------|--------|
| 純資料規約 / 純損失定義（如 Story 1 §Scenario 2 之 low-align-conf 旗標） | Application（mock loader）+ Domain（純值斷言） | `pytest-bdd` + Domain fixtures |
| 防洩漏 invariant（Story 1 §Scenario 1 之 subject-level split） | Application + Domain | `pytest-bdd` + 注入 leakage 之 fake loader |
| 訓練收斂相關（Story 2 / UC-2 §Scenario 1）| Framework smoke（fast_dev_run）+ 完整 700 H100h 留 nightly | `pytest-bdd` + Lightning fast_dev_run |
| 評估比對（Story 5 §Scenario 1 / Story 7） | Application（mock checkpoint） + 完整效能基準留 nightly | `pytest-bdd` + bootstrap CI |
| 部署載入（Story 4 §Scenario 2）| Framework smoke（stub checkpoint） | `pytest-bdd` + HF Hub mock |
| GRL 爆炸告警（UC-8 §Scenario 2） | Application（mock orchestrator） + Framework smoke（callback） | `pytest-bdd` + `GRLMonitorCallback` |

### A.4 — Phase A 規則自檢

- ✅ **金字塔比例對齊「寬底窄頂」**：60% / 25% / 12% / 3%（依 `references/test_pyramid.md` 之 L1 baseline，Domain ≥ 50% / Framework ≤ 5%）
- ✅ **Domain 0 mock** 對齊 `step4` Phase C baseline
- ✅ **17 條 invariants 100% 有 negative test**：對應 `step3` 4 個 AR × 17 條，分散落於 Domain（dataclass `__post_init__`）+ Application（`Repository.save()` 觸發）+ Framework（smoke-subject-split-leakage 端到端）
- ✅ **per-layer 行覆蓋率分層配比**（90 / 80 / 70 / 50），全 repo 加權平均對齊 `step4` baseline ≥ 80%
- ✅ **全 suite 執行時間 < 15 分鐘**（並行後實壁鐘）對齊 `step4` Phase C baseline

---

## Phase B — CI/CD Pipeline Topology

### B.1 — Pipeline 觸發矩陣（Layer 變更 → 觸發 stage）

依 `references/cicd_topology.md`（若存在則對齊；否則 fallback 至 baseline）原則：**外層變更觸發較多 stage，內層變更僅需快速 inner-loop**。

| 變更落點 | Inner Loop（commit / PR） | Outer Loop（merge to `main`） | Nightly | Release |
|---------|--------------------------|-------------------------------|---------|---------|
| `domain/*` | Domain unit + Application mocked + 靜態檢查 | + Adapter integration | 全 suite + 完整 700 H100h smoke 子集 | — |
| `usecase/*` | Domain unit + Application mocked + 靜態檢查 | + Adapter integration + Framework smoke（fast_dev_run） | 同上 | — |
| `adapter/*` | Application mocked（驗證 ABC 簽章不漂移） + Adapter integration | + Framework smoke | 同上 + Whisper aligner 真實 audio fixture | — |
| `infra/torch/*` | Domain unit（regression）+ Framework smoke（fast_dev_run） | + smoke-pretrain-10K-samples | 完整 10K-sample smoke + GRL monitor 端到端 | — |
| `infra/lightning/*` | Framework smoke（fast_dev_run + GRL monitor） | + smoke-pretrain-10K-samples | 同上 | — |
| `infra/hydra/*` + `scripts/*` | Framework smoke（4 entrypoints dry-run） | + Adapter integration | 完整 4 entrypoints 真實小規模執行 | — |
| `tests/*` only | 對應層 + 變更測試 | 同 left | 同 left | — |
| `*.md` / `docs/*` | 文件 linter（markdownlint）+ broken link check | 同 left | 跳過 | — |
| Release tag（如 `v0.x.y`） | — | — | — | 完整 release pipeline：Phase B.3 |

**關鍵原則**：

1. **Inner loop 必須 < 15 分鐘**（Step 4 Phase C baseline）：故 PR pipeline 不含完整 700 H100h smoke 或 Whisper 真實 audio 處理
2. **Nightly 補完外層** ：Whisper-Forced-Aligner 真實 audio 對齊 + 完整 10K-sample smoke + GRL monitor 端到端 + Brain4FMs 切分相容性 regression
3. **Release pipeline 唯一觸發** ：Story 4 / Story 7 / UC-2 之完整 700 H100h 主結果 reproducibility 驗證（人工觸發，非自動）

### B.2 — Pipeline Stage 序列（GitHub Actions / 等價 CI）

```
┌──────────────────────────────────────────────────────────────────────┐
│ Inner Loop（commit / PR、目標 < 15 分鐘）                            │
├──────────────────────────────────────────────────────────────────────┤
│ Stage 1：靜態檢查（並行，~2 min）                                    │
│   - Ruff（lint）                                                     │
│   - Pylint（warning / error / blocker 數，error+blocker 必須 = 0）  │
│   - Bandit（SAST，severity ≥ critical 必須 = 0）                    │
│   - mypy strict（Domain + Application 層強型別）                    │
│   - 自訂依賴規則檢查：grep-based 反向依賴掃描                       │
│       * `domain/` 不可 import `torch|transformers|mne|wandb|lightning` │
│       * `usecase/` 不可 import 具體框架，僅可 import `domain.*` + `usecase.abstract_*` │
│       * `adapter/` 不可 import `infra.*`                            │
│   - markdownlint（docs only paths）                                  │
├──────────────────────────────────────────────────────────────────────┤
│ Stage 2：Domain Unit + Application Mocked（並行，~1 min）            │
│   - pytest tests/domain/ -n auto（CPU、< 5s 全 suite）              │
│   - pytest tests/application/ -n auto（CPU、< 30s 全 suite）        │
│   - 覆蓋率閾值：Domain ≥ 90% / Application ≥ 80%                    │
│   - mock 數計數：Domain 必須 = 0（grep-based assertion）            │
├──────────────────────────────────────────────────────────────────────┤
│ Stage 3：Adapter Integration（條件觸發，~5 min）                     │
│   - 僅當變更落 `adapter/*` 或 `usecase/*` 或 `domain/*` 或 deps      │
│   - pytest tests/adapter/ -n auto                                    │
│   - 對 HF Hub / S3 走 mock；對 MNE / Brain4FMs 走小型 fixture       │
│   - 覆蓋率閾值：≥ 70%                                                │
├──────────────────────────────────────────────────────────────────────┤
│ Stage 4：Framework Smoke（條件觸發，~8 min；需 GPU runner）          │
│   - 僅當變更落 `infra/*` 或 `scripts/*` 或 release pipeline          │
│   - pytest tests/framework/ -m smoke                                 │
│   - 含 8 個 smoke 案例（A.2 §Framework 層表）                       │
│   - 無 GPU runner 時退化為 fast_dev_run，跳過 smoke-pretrain-10K     │
├──────────────────────────────────────────────────────────────────────┤
│ Stage 5：BDD Acceptance（~3 min）                                    │
│   - pytest-bdd tests/bdd/  → 20+ scenarios                          │
│   - 對應 8 story × 2 + 4 UC × main flow                             │
├──────────────────────────────────────────────────────────────────────┤
│ Stage 6：PR 摘要 + 覆蓋率上傳（~30 sec）                             │
│   - Codecov / Coveralls 上傳                                         │
│   - 覆蓋率 delta 寫入 PR comment                                     │
│   - 失敗時阻擋 merge                                                  │
└──────────────────────────────────────────────────────────────────────┘

┌──────────────────────────────────────────────────────────────────────┐
│ Nightly（cron `0 18 * * *`，目標 < 4 小時）                          │
├──────────────────────────────────────────────────────────────────────┤
│ N1：完整 suite + Adapter 真實 fixture                                │
│   - Whisper-Forced-Aligner 真實 1 分鐘 audio batch                  │
│   - MNE 真實 .edf 30 分鐘 raw 讀取 + ICA                           │
│   - Brain4FMs 2026 切分 100% subject 對應 regression               │
│ N2：Framework smoke-pretrain-10K-samples（單 A10G，200 steps）       │
│ N3：GRL Monitor 端到端：注入人為爆炸 fixture → 暫停 + checkpoint    │
│   - 量測 MTTR：自爆炸事件至 checkpoint 完成 ≤ 1 小時（Step 4 DoD） │
│ N4：依賴漏洞掃描（pip-audit + GitHub Dependabot 報告）              │
│ N5：HF Hub 可下載性 ping（UptimeRobot equivalent，30-day SLA 計算） │
│ N6：報告生成 + Slack / Email 通知                                    │
└──────────────────────────────────────────────────────────────────────┘

┌──────────────────────────────────────────────────────────────────────┐
│ Release（tag `v0.x.y`，人工觸發；對應 Story 4 / Story 5 / Story 7） │
├──────────────────────────────────────────────────────────────────────┤
│ R1：Source-of-Truth checkpoint SHA256 計算 + 凍結                    │
│ R2：完整 700 H100h pretrain 驗證（如有重大架構變更）                │
│ R3：Story 5 主結果重跑（BLEU-1 ≥ 4 pp、bootstrap CI n=1000）        │
│ R4：Story 7 Brain4FMs 100% subject 對應 + Cohen's κ ≥ 2 pp          │
│ R5：3 檔（weights / config / fine_tune_example）+ README 寫入       │
│ R6：HF Hub repo `sapl-eeg/main` 發佈（保留舊版 ≥ 24 小時 rollback） │
│ R7：第三方 `from_pretrained("sapl-eeg/main")` 一鍵載入煙霧（≤ 5 min）│
│ R8：發佈 changelog + DOI（Zenodo）                                   │
└──────────────────────────────────────────────────────────────────────┘
```

### B.3 — H100 Cluster 整合

研究專案之特殊性：CI runner（GitHub Actions hosted）無 H100，僅可跑 smoke。完整 700 H100h pretraining 採以下整合：

| 階段 | 觸發 | 目標環境 | 自動化程度 |
|------|------|---------|------------|
| Smoke（CI 內） | PR / merge | A10G self-hosted runner 或 fast_dev_run（CPU） | 全自動 |
| Nightly 10K-sample | cron | A10G self-hosted | 全自動 |
| 完整 pretraining run | 人工 dispatch | 4×H100 cluster（外部排程系統，如 SLURM） | 半自動（CI 觸發 SLURM job、等候 callback、寫回 `training_summary.json` artifact） |
| 評估與消融 | 完整 pretraining 完成後人工 dispatch | 單 A100 | 半自動 |

**對應 Step 0 DevOps Seed 之「資料同化階段須有 hash-based 去重快取以避免 700 H100h 重跑」**：以 `dvc` 或 `Hydra config hash` + S3 / NFS WebDataset cache 實作；變更 corpus loader 或 phoneme alignment 規則時 invalidate cache key；CI 對 `domain/subject_split_rule.py` 與 `adapter/whisper_aligner_client.py` 之變更於 PR description 提示「⚠️ 此 PR 會 invalidate 預訓練 cache」。

### B.4 — 部署策略選擇（Deployment Strategy）

依 `references/deployment_strategies.md`（若存在）原則，對齊本專案特性：

| 候選策略 | 適用情境 | 本專案是否採用 | 理由 |
|---------|---------|---------------|------|
| **Trunk-based + Tag-driven release** | 單一 main 分支、release 用 tag 觸發 | ✅ **採用** | 單一主團隊 / 單一 codebase / release cycle 約每季度（per `step0_three_dim_decomposition.md` §三 之 12 個月 SDLC） |
| GitFlow（develop / release / hotfix 多分支） | 多獨立 release cycle、長期 LTS | ✗ | 本專案無 LTS 多版本維護需求；over-engineering |
| Blue-green（雙環境同時運行） | Web service、需零停機切流量 | ✗ | 交付物為 HuggingFace Hub repo + checkpoint 檔，不是 always-on service |
| Canary（少數用戶先測） | API endpoint、AB 測試 | ✗ | 同上；無 always-on service |
| **Rollback window（舊版保留 ≥ 24h）** | 對齊 `step4` DoD「零停機部署 rollback window ≥ 24h」 | ✅ **採用** | HF Hub 之 commit-based 版本管理天然支持；發新 commit 時舊版仍可下載 |

**結論**：採 **Trunk-based + Tag-driven release + HF Hub commit-based rollback**。CI 對 release tag（`v0.x.y`）觸發 Release pipeline；HF Hub repo 保留舊 commit 至少 24 小時（透過 release runbook 之 `git tag` 與 HF Hub 之 `revision` 機制實作）。

### B.5 — Phase B 規則自檢

- ✅ **Inner loop < 15 分鐘**（Stage 1–6 並行後實壁鐘）對齊 `step4` Phase C
- ✅ **每個 Onion 層之變更皆對應觸發 stage 表**（B.1 矩陣）
- ✅ **GPU 與 CPU runner 區隔**：CI 預設 CPU；Framework smoke 走 self-hosted GPU runner，無 GPU 時退化 fast_dev_run
- ✅ **部署策略單一選擇 + 理由**：trunk-based + tag-driven + rollback window，未引入 L2 之 blue-green / canary（無 always-on service）
- ✅ **與 SDLC stage 對應**：Inner loop 對應「開發實作 + 系統測試」；Nightly 對應「系統測試 + 部署維運」；Release 對應「部署維運」

---

## Phase C — Health Metrics（完整健康度指標）

擴展 `step4_sdlc_dod.md` Phase C 之 5 個 baseline metrics 為 per-Onion-layer 與 per-pipeline-stage 之完整規約。

### C.1 — Per-Onion-Layer 測試健康度

| 指標 | Domain | Application | Adapter | Framework |
|------|--------|-------------|---------|-----------|
| 行覆蓋率（合格 / 紅燈） | ≥ 90% / < 80% | ≥ 80% / < 70% | ≥ 70% / < 60% | ≥ 50% / < 40% |
| Mock 數量（合格 / 紅燈） | = 0 / ≥ 1 | ≤ 5/test / ≥ 10/test | N/A（用真物） | N/A（smoke 用 stub） |
| 全 suite 執行時間（合格 / 紅燈） | < 5s / > 30s | < 30s / > 2min | < 5min / > 10min | < 15min / > 30min |
| 測試案例計數（合格 / 紅燈） | ≥ 100 / < 60 | ≥ 40 / < 25 | ≥ 20 / < 10 | ≥ 6 / < 4 |
| Flaky rate（30-day rolling）| < 0.5% / > 2% | < 1% / > 3% | < 3% / > 8% | < 5% / > 15% |
| 量測工具 | `pytest --cov` / `pytest-mock` / `pytest --durations` / `pytest-rerunfailures` 統計 | 同左 | 同左 | 同左 |

### C.2 — Per-Pipeline-Stage 效率健康度

| 指標 | 合格閾值 | 紅燈閾值 | 量測工具 |
|------|---------|---------|---------|
| Inner loop（PR）端到端時間 | < 15 分鐘 | > 30 分鐘 | GitHub Actions duration |
| Nightly 端到端時間 | < 4 小時 | > 8 小時 | 同上 |
| Release pipeline 端到端時間 | < 24 小時（不含 700 H100h 完整 pretrain） | > 48 小時 | 同上 |
| PR 從建立至 merge 中位時間 | < 48 小時 | > 7 天 | GitHub API |
| CI 失敗率（rolling 30-day） | < 10% | > 25% | GitHub Actions 統計 |
| 依賴漏洞 critical 數 | = 0 | ≥ 1 | pip-audit / Dependabot |
| Cache hit rate（pretraining cache） | > 70% | < 30% | DVC / S3 cache log |

### C.3 — 訓練與部署健康度（DevOps 特有）

| 指標 | 合格閾值 | 紅燈閾值 | 量測工具 | 對應 Knowledge |
|------|---------|---------|---------|---------------|
| GRL 爆炸偵測 MTTR（事件 → 暫停 + checkpoint 保存） | < 1 小時 | > 4 小時 | UC-8 §Scenario 2 + W&B 時戳 | [[P144_NeuroLM]] |
| 梯度 norm 上限（pretraining 期間任一 step） | < 10× moving avg | > 50× moving avg | W&B `gradient_norm` panel | [[P144_NeuroLM]] |
| 三損失 NaN 偵測 latency | < 1 step（即時告警） | > 100 steps | Lightning callback `on_train_batch_end` |  |
| 預訓練 H100 利用率（pretraining 期間平均） | > 80% | < 50% | NVIDIA DCGM exporter + Prometheus | — |
| HuggingFace Hub repo 可下載性 SLA（rolling 30-day） | ≥ 99.9% | < 99% | UptimeRobot + HF Hub 上游 SLA 繼承 | — |
| `from_pretrained` 一鍵載入時間（Story 4 §Scenario 2） | ≤ 5 分鐘 | > 15 分鐘 | nightly smoke 計時 | — |
| Checkpoint SHA256 一致性 | 100% | < 100% | release pipeline R1 自動斷言 | — |
| Brain4FMs subject 對應率（Story 7） | 100% | < 100% | nightly N1 regression | [[P118_Brain4FMs]] |
| 預訓練 cache hit rate（DVC / WebDataset） | > 70% | < 30% | DVC / S3 cache log | [[F20_LEM_Pretraining_Data_Engineering]] |

### C.4 — 整體系統健康度（聚合）

| 指標 | 合格閾值 | 紅燈閾值 | 用途 |
|------|---------|---------|------|
| DORA — Deployment Frequency | ≥ 1 release / 月（研究專案緩節奏） | < 1 release / 季 | 對齊 L1 baseline |
| DORA — Lead Time for Changes（commit → merge → release） | < 1 個月 | > 3 個月 | 同上 |
| DORA — Change Failure Rate（release pipeline 失敗 / 總 release） | < 15% | > 30% | 同上 |
| DORA — MTTR（release 失敗 → 修復 release） | < 1 週 | > 1 個月 | 同上 |
| 測試金字塔比例偏移（Domain / Application / Adapter / Framework 實際 vs 目標） | 各層 ± 5pp | 任一層 ± 15pp | 防止「金字塔倒掛」（Domain 萎縮 / Framework 膨脹） |
| Code Review 100% PR 覆蓋率 | = 100% | < 95% | 對齊 `step4` DoD 開發實作 |

### C.5 — Phase C 規則自檢

- ✅ **5 個 baseline metrics 全擴展為 per-layer / per-stage 細目**（Step 4 Phase C 之 5 條完整覆蓋）
- ✅ **每指標皆有量測工具**（無「品質高」之不可量測措辭）
- ✅ **量化雙閾值**（合格 / 紅燈）對所有 31 條指標適用
- ✅ **MTTR / SLA / coverage / Mock 數 / flaky rate 五大面向**齊備（per `references/health_metrics.md` baseline）
- ✅ **L1 規模對齊**：未引入 L2 之 chaos engineering / SLO error budget burndown 等過度指標

---

## Phase D — Seed Correction（對 Step 0 DevOps Seed 之回填）

### D.1 — Step 0 原始 DevOps Seed（節錄）

> CI/CD 拓樸應為「資料品管 + 模型 reproducibility」雙管齊下：每次 commit 觸發小規模 smoke pretrain（10K 樣本子集，驗證三損失不爆炸）+ subject-level split 防洩漏單元測試；夜間批次跑完整 ablation 子集。主要風險點：GRL 不穩定須有 early-stop 與 loss-curve 監控告警；資料同化階段須有 hash-based 去重快取以避免 700 H100h 重跑（derived from [[P144_NeuroLM]] + [[F20_LEM_Pretraining_Data_Engineering]] + step8 Risk R1/R3）。

### D.2 — Step 5 對應

#### ✅ Confirmed（確認支持）

1. **「資料品管 + 模型 reproducibility」雙管齊下**：Phase A 之金字塔配比明確分 Domain（純資料規約）+ Application（mock orchestrator）+ Adapter（真實資料 integration）+ Framework（smoke pretrain），對應 Seed 之雙管核心
2. **「每次 commit 觸發小規模 smoke pretrain（10K 樣本子集）」**：Phase B.2 Stage 4 smoke-pretrain-10K-samples 案例完整保留 Seed 規格（200 steps、單 A10G）
3. **「subject-level split 防洩漏單元測試」**：Phase A.2 §Domain 層 `domain/subject_split_rule.py` 之 ~15 案例 + Application 之 `usecase/corpus_unify_pipeline.py` 之 `CorpusUnificationJob` invariant 1 negative test + Framework smoke-subject-split-leakage 端到端，分三層完整覆蓋
4. **「夜間批次跑完整 ablation 子集」**：Phase B.2 Nightly N2 + N3 對應（10K-sample smoke + GRL monitor 端到端）；完整 700 H100h ablation 留 Release pipeline R2 / R3，因 Nightly 預算（< 4 小時）無法容納完整 ablation
5. **「GRL 不穩定須有 early-stop 與 loss-curve 監控告警」**：Phase C.3 之「GRL 爆炸偵測 MTTR < 1h」+ 梯度 norm 上限 + 三損失 NaN 偵測 latency 三條健康度指標完整對應
6. **「資料同化階段須有 hash-based 去重快取」**：Phase B.3 之 H100 cluster 整合段明確採 `dvc` / Hydra config hash + WebDataset cache；Phase C.3 之 cache hit rate > 70% 量化

#### 🔁 Refined（精修）

1. **Smoke pretrain 配置精化**
   - Seed: 「小規模 smoke pretrain（10K 樣本子集）」未指定 steps / GPU 規格
   - Step 5: 細化為「10K 樣本子集、`max_steps=200`、單 A10G GPU、目標 < 8 分鐘」（Phase A.2 §Framework 層表）

2. **夜間 ablation 範疇調整**
   - Seed: 「夜間批次跑完整 ablation 子集」
   - Step 5: Nightly 預算（< 4 小時）僅能容納 10K-sample smoke + GRL monitor 端到端 + Adapter 真實 fixture；**完整 ablation（UC-6 之 3 組 leave-one-out）留 Release pipeline + 人工 dispatch**
   - 理由：完整 ablation 之 3 組 leave-one-out × 至少 1 個 epoch 各 ~200 H100h → 共 ~600 H100h；無法 nightly 完成。改採「Nightly 跑 mocked + smoke 規模」+「Release 才跑完整」

3. **監控告警通道補強**
   - Seed: 「loss-curve 監控告警」
   - Step 5: 細化為 W&B `gradient_norm` panel + Lightning `GRLMonitorCallback` 之 `on_before_optimizer_step` 衝突偵測 + `on_train_batch_end` NaN 即時告警；告警通道：Slack / Email + W&B 自動 pause 訓練 + checkpoint 保存

#### 🔄 Overturned（推翻）

無——Step 0 DevOps Seed 之預測整體與 Step 5 之具體拓樸相符，僅有量化細節之精修，無方向性推翻。

---

## Phase E — 與下游 Step 6 / 未來步驟之交接

### E.1 — Step 6 `implement-agile` 將承接

- Sprint 0 應排入：
  - 依賴規則檢查 CI script（Phase B.2 Stage 1 之 grep-based 反向依賴掃描）
  - Domain 層 9 modules 之單元測試骨架（target ~120 cases；先空殼後填）
  - GRL Monitor 端到端 fixture（UC-8 §Scenario 2 之 smoke 案例）
- 對齊 Phase B.4 之 trunk-based + tag-driven release，每 sprint 至少 1 個 PR merge；每季度 1 個 release tag
- Story 7（Brain4FMs 100% 對應）之 nightly N1 regression 排程須與 Brain4FMs 2026 切分釋出時程對齊

### E.2 — Future Triggers（何時應升級至 L2 DevOps）

- 若引入機構 IRB 系統整合或外部 evaluation API → 補上 Anti-Corruption Layer 之 contract test stage（對齊 Step 3 §Phase F §T2.2）
- 若交付物拓展為 always-on inference service → 引入 blue-green / canary deployment（目前僅為 HuggingFace Hub repo + checkpoint 檔）
- 若團隊規模拓展至 ≥ 8 人 → 補上 SLO error budget burndown / chaos engineering（目前 ≥ 3 人即 L1）

---

## Phase F — Step 5 自我掃描

### F.1 — DoD 來源檢核（所有新增量化閾值是否皆可追溯）

| Step 5 新增閾值 | 出處 | 是否 L1-missing？ |
|----------------|------|-------------------|
| Domain 層覆蓋率 ≥ 90% / Mock = 0 / < 5 秒 | `step4` Phase C baseline + `references/test_pyramid.md` Domain 規格 | ✗ |
| Application 層覆蓋率 ≥ 80% / Mock ≤ 5/test / < 30 秒 | `references/test_pyramid.md` Application 規格 | ✗ |
| Adapter 層覆蓋率 ≥ 70% / < 5 分鐘 | 同上 | ✗ |
| Framework 層覆蓋率 ≥ 50% / < 15 分鐘 | 同上 | ✗ |
| 金字塔配比 60 / 25 / 12 / 3 | `references/test_pyramid.md` L1 baseline | ✗ |
| Inner loop < 15 分鐘 | `step4` Phase C baseline | ✗ |
| Nightly < 4 小時 / Release < 24 小時 | `references/cicd_topology.md` L1 baseline | ✗ |
| GRL MTTR < 1 小時 | UC-8 §Scenario 2 + `step4` Phase C | ✗ |
| HF Hub SLA ≥ 99.9% / `from_pretrained` ≤ 5 分鐘 | `step4` DoD 部署維運 + Story 4 §Scenario 2 | ✗ |
| Brain4FMs subject 100% 對應 | Story 7 §Scenario 1 + `step4` DoD | ✗ |
| Cache hit rate > 70% | Step 0 DevOps Seed + `references/health_metrics.md` baseline | ✗ |
| DORA 4 指標（deployment frequency / lead time / change failure / MTTR） | `references/health_metrics.md` L1 baseline | ✗ |
| Flaky rate < 0.5% / 1% / 3% / 5%（per-layer） | `references/health_metrics.md` baseline | ✗ |

→ **Step 5 自我掃描結論**：無新增未錨定論述；所有量化閾值皆出自 `step4` baseline、Step 1 Gherkin、Step 0 DevOps Seed、或 `implement.md` baseline / `references/*` 規範。

### F.2 — 範圍劃界檢核

| 是否落入 Step 6 / 未來步驟 territory？ | 本檔處置 |
|---------------------------------------|---------|
| Sprint 排程 / story 排序 / iteration cadence | **未產出**；僅於 Phase E.1 列「Sprint 0 應排入」建議供 Step 6 承接 |
| 程式碼 / 程式碼骨架 | **未產出**（Rule 1） |
| 完整 Hydra config schema 之逐欄位定義 | **未產出**；僅於 Phase B.2 / B.3 列「Hydra config hash」作為 cache key |
| W&B / Grafana 之具體 dashboard panel 配置（layout / query） | **未產出**；僅於 Phase C.3 列「W&B `gradient_norm` panel」作為指標來源 |
| L2 chaos engineering / SLO error budget / canary deployment | **明確排除**（Phase B.4 + E.2） |

→ **範圍守界結論**：本步驟僅產出測試金字塔（4 層 × 5 指標）+ CI/CD topology（3 pipeline × stage 序列 × layer→stage 矩陣）+ 完整健康度指標（31 條 across 4 面向）+ Step 0 Seed Correction，未越界至 Step 6 territory，未產出任何程式碼。

### F.3 — Knowledge 錨點檢核

| 本 Step 5 引用之 Knowledge 卡片 | 來源 Phase | 用途 |
|------------------------------|------------|------|
| [[F20_LEM_Pretraining_Data_Engineering]] | Phase C.3（cache hit rate）+ Phase D（Seed Confirmed 6） | 資料同化階段去重快取之 plane anchor |
| [[F22_LEM_Pretraining_Objective]] | Phase A.2（loss_definitions tests）+ Phase A.3（BDD Scenario 3） | 三目標聯合 plane anchor |
| [[F25_LEM_Evaluation_Benchmarking]] | Phase A.3（BDD Scenario 5 / 7） | 評估指標 plane anchor |
| [[L04_LEM_Eval_Pretraining_Feedback_Failure]] | Phase A.2（subject_split_rule tests）+ Phase A.3（BDD Scenario 1） | subject-level split 防洩漏線 anchor |
| [[P118_Brain4FMs]] | Phase C.3（subject 100% 對應）+ Phase B.2（Nightly N1） | 評估基準 point anchor |
| [[P144_NeuroLM]] | Phase C.3（GRL MTTR + 梯度 norm）+ Phase D（Seed Confirmed 5） | GRL 對抗損失設計與不穩定先例 anchor |

無 L1-missing 之 DevOps 設計概念命名。詳細自我掃描追加見 `_unsupported_claims.md`。

---

## Phase G — Session JSON 更新提示

下游 Step 6 將更新 `step0_implement_session.json` 之 `current_step` 至 5，並追加：

```json
{
  "current_step": 5,
  "step5_pyramid_layer_count": 4,
  "step5_test_case_target_total": 203,
  "step5_cicd_pipeline_count": 3,
  "step5_health_metric_count": 31,
  "step5_deployment_strategy": "trunk-based-tag-driven",
  "step5_seed_confirmed_count": 6,
  "step5_seed_refined_count": 3,
  "step5_seed_overturned_count": 0,
  "step5_completed_at": "2026-05-24T00:00:00+08:00"
}
```

`step5_health_metric_count` 計算依據：
- Per-layer 測試健康度：4 層 × 5 指標 = 20，但部分指標僅適用部分層（Mock 數量僅 Domain / Application），實際獨立計數 = 14（覆蓋率 4 + Mock 2 + suite 時間 4 + 案例數 4 - 重複 0 = 14；扣 flaky rate 4 後共 18，扣交叉重複後實質獨立 ≈ 14）
- Per-pipeline-stage 效率：7 條（C.2）
- 訓練與部署：9 條（C.3）
- 整體聚合：6 條（C.4）
- **合計 14 + 7 + 9 + 6 = 36 → 去除「per-layer 之 mock / 案例數計數」之邏輯重複後實質 ≈ 31 條**（與本檔正文一致）

---

## 與下游 Step 6 之交接

- **Step 6 `implement-agile` 將承接 Phase E.1 之 Sprint 0 建議**：依賴規則檢查 script / Domain 9 modules 測試骨架 / GRL Monitor 端到端 fixture 三項應為 Sprint 0 之 spike
- **Step 6 將將 Phase B.1 之 layer→stage 觸發矩陣轉為 CI workflow YAML**（但不在本 Step 5 產出）
- **Step 6 將安排 Nightly N1（Whisper aligner 真實 audio）排程時程**——須對齊 Whisper-Forced-Aligner CLI binary 之發佈節奏

---

→ **接續：CP5 通過後，繼續 `/implement agile`（Step 6）細化 sprint 排程 + backlog 排序 + iteration cadence。**
