# Step 1 — User Stories（SAPL-EEG）

> **上游依據**：`step0_three_dim_decomposition.md`（功能 × 架構 × 過程三維拆解）+ `step0_knowledge_anchors.md`（35 張保留卡片）+ `step8_hypothesis_specification.md`（H1：BLEU-1 ≥ 4 pp）
> **session_id**：20260524_sapl-eeg
> **日期**：2026-05-24
> **輸出語言**：繁體中文（zh-Hant）
> **本步驟方法論**：以「使用者價值切片（Vertical Slice）」拆解 Step 0 的功能需求段落，對應 Step 0 Agile Seed 之三大 Epic（E1 資料工程 / E2 預訓練與消融 / E3 微調與評估）。每則 Story 給出：(a) 角色 × 動機 × 價值敘事、(b) Gherkin Given-When-Then 驗收條件、(c) INVEST 六向量評分（1–5）、(d) Knowledge 錨點、(e) 直接依賴與下游 Story、(f) 升級為 Use Case 規格的觸發條件。

---

## 1. 角色（Personas）

| Persona | 來源 | 主要關切 |
|---------|------|---------|
| **P1 — 非侵入式語音 BCI 研究者**（主要使用者） | [[B04_LEM_system]] §7a + step8 §Population | 想在自家小規模語音解碼資料上 fine-tune 一個族群級預訓練檢查點，而不必自己預訓練；關心跨受試者表現是否真的高於既有基準。 |
| **P2 — SAPL-EEG 主作者／實作工程師**（內部使用者） | Step 0 §三、工程過程維度 | 必須在 12 個月 / 3000 H100h 預算內完成 3 次預訓練與全部消融與泛化評估；關心訓練穩定性、GRL 排程、預算守門。 |
| **P3 — LEM 基準維護者**（次要使用者；[[P118_Brain4FMs]]） | step0 §一 末段 | 期望 SAPL-EEG 之 BCI-IV-2a / TUH 結果能無痛整合進 2026 Brain4FMs 標準切分。 |
| **P4 — 同儕審稿者／可重現性審查者**（外部使用者） | step8 §Risk R4 + Hypothesis Traceability | 將檢查資料切分是否洩漏、基準是否公平重訓、模型卡與 BibTeX 是否一致。 |

---

## 2. Epic 結構（Vertical Slices）

| Epic | Bounded Context（來自 Step 0 DDD Seed） | 對應 Sprint | 主要交付 |
|------|---------------------------------------|------------|---------|
| **E1 — Pretraining Data Pipeline** | Pretraining Data Pipeline BC | Sprint 1–4 | 6 語料統一前處理 + 強制音素對齊 + subject-level split |
| **E2 — Foundation Model Training** | Foundation Model Training BC | Sprint 5–18 | 三目標聯合預訓練、GRL 排程、3 次運行 |
| **E3 — Evaluation & Benchmark Harness** | Evaluation & Benchmark Harness BC | Sprint 19–26 | held-out fine-tune、BLEU/Acc/rank、消融、BCI-IV-2a/TUH 泛化、檢查點釋出 |

Stories 編號慣例：`US-<epic>.<seq>`，例如 `US-E1.01`。

---

## 3. User Stories

### Epic 1（E1）— Pretraining Data Pipeline

---

#### US-E1.01 — 多語料統一前處理

**敘事**
作為 **P2（SAPL-EEG 實作工程師）**，
我想要 **一條可重入的多語料前處理流水線（resample 256 Hz、64 ch ICA、bandpass、epoch 對齊）**，
以便 **6 個來源異質的公開語料（Chisco / 3M-CPSEED / Thinking-Out-Loud / ChineseEEG / KARA-ONE / ArEEG）能合併為單一張量規格供下游建模使用**。

**Gherkin 驗收條件**

```gherkin
Feature: 多語料統一前處理
  Background:
    Given 已從原始倉庫下載 6 個語料的 raw EDF/BDF/MAT 檔
      And 各語料的取樣率（128–1000 Hz）與通道數（16/23/64/128 ch）異質
      And 已宣告統一規格為 256 Hz、64 ch、bandpass 0.5–80 Hz

  Scenario: 單一語料完成標準化
    Given 一個原始 Chisco 受試者檔
    When 執行 preprocess_pipeline(corpus="chisco", subject="S03")
    Then 輸出 .npz 形狀為 (n_trials, 64, T_samples)
      And 取樣率 metadata 等於 256
      And 經 ICA 移除眼動成分後殘差變異 ≤ 原訊號 5%

  Scenario: 跨語料 schema 一致
    Given 已對 6 個語料分別完成 preprocess_pipeline
    When 呼叫 dataset_loader.verify_schema()
    Then 6 個語料皆通過 schema 一致性檢查
      And 通道命名統一遵循 10-20 + 衍生 64 ch 對映表
      And 不存在任何 NaN / Inf 樣本

  Scenario: 失敗時保持冪等
    Given preprocess_pipeline 對某 subject 已成功執行
    When 重複執行同一指令
    Then 偵測 hash-based cache 命中且跳過運算
      And 輸出檔案位元組完全一致
```

**INVEST 評分**

| 維度 | 分數 | 註記 |
|------|------|------|
| Independent | 4 | 與 US-E1.02 音素對齊解耦，可獨立完成 |
| Negotiable | 3 | bandpass 上界 80 vs 100 Hz、ICA 演算法可協商 |
| Valuable | 5 | 缺此則所有下游 epic 無法啟動 |
| Estimable | 4 | 各語料工程量已知（約 2 sprint） |
| Small | 3 | 範圍偏大，可進一步切為 6 個 per-corpus 子 story；但保留為單一 vertical slice 以利 schema 統一 |
| Testable | 5 | 三個 Scenario 皆可機器驗證 |

**Knowledge 錨點**：[[F20_LEM_Pretraining_Data_Engineering]]、[[F23_LEM_Channel_Flexibility]]、[[P124_Channel-as-Sentence_Tokenization]]、[[P152_TUEG]]

**依賴**：無（root story）
**下游**：US-E1.02、US-E1.03

---

#### US-E1.02 — 音素起始強制對齊

**敘事**
作為 **P2**，
我想要 **一條 Whisper-Forced-Aligner + 多語言 G2P 的音素級對齊管線**，
以便 **缺乏音素標註的語料（Thinking-Out-Loud、KARA-ONE 等）能取得 SAPL-EEG L_mask 所需的 phoneme-onset 時間軸**。

**Gherkin 驗收條件**

```gherkin
Feature: 音素起始強制對齊
  Background:
    Given 已有 US-E1.01 產出的 256 Hz EEG epoch
      And 部分語料附音檔，部分僅有試驗標記

  Scenario: 有音訊的語料完成對齊
    Given 一段 Chisco 朗讀任務的 wav + 文字稿
    When 執行 force_align(audio, transcript, lang="zh")
    Then 輸出每個音素的 (start_ms, end_ms, phoneme_label)
      And 對 200 個隨機樣本與波形手檢，誤差 < 30 ms 的比例 ≥ 90%

  Scenario: 缺音訊語料採文本級退路
    Given 一段 KARA-ONE 想像語音試驗（無音訊）
    When 執行 g2p_estimate(transcript, lang="en")
    Then 輸出音素序列與相對於試驗起點的等距估時
      And 在 metadata 標記 alignment_source = "g2p_estimate"

  Scenario: 對齊作為 corpus contribution 可釋出
    Given 6 語料皆完成音素對齊
    When 執行 export_phoneme_annotations()
    Then 產出 phoneme_annotations.tsv 與授權聲明檔
      And 通過 git-LFS 上傳前的格式檢查
```

**INVEST 評分**

| 維度 | 分數 | 註記 |
|------|------|------|
| Independent | 3 | 必須在 US-E1.01 之後 |
| Negotiable | 4 | g2p_estimate 演算法、退路策略可協商 |
| Valuable | 5 | 缺此則 L_mask 無法定義，整套預訓練目標瓦解 |
| Estimable | 3 | 多語言 G2P 工具鏈未知不確定性 ±0.5 sprint |
| Small | 4 | 約 1 sprint |
| Testable | 5 | 三個 Scenario 含定量門檻（30 ms / 90%） |

**Knowledge 錨點**：[[F22_LEM_Pretraining_Objective]] §Theme 1、[[F20_LEM_Pretraining_Data_Engineering]] §F→A 回饋線斷裂、step8 §Risk R1

**依賴**：US-E1.01
**下游**：US-E2.01（L_mask 損失）

---

#### US-E1.03 — Subject-Level Split 防洩漏切分

**敘事**
作為 **P4（同儕審稿者）**，
我想要 **跨語料一致的 subject-level（而非 trial-level）train/val/held-out 切分產生器**，
以便 **驗證 SAPL-EEG 在跨受試者開放詞彙設置下，held-out 10% 受試者於預訓練中真的從未見過**。

**Gherkin 驗收條件**

```gherkin
Feature: Subject-Level Split 防洩漏
  Background:
    Given 6 語料的受試者識別碼已標準化為 "{corpus}_{subject_id}"

  Scenario: 切分後不存在受試者洩漏
    Given 已執行 make_subject_split(seed=42, holdout_ratio=0.1)
    When 計算 intersection(train_subjects, holdout_subjects)
    Then 結果為空集合
      And 於每個語料 holdout 受試者比例介於 [9%, 11%]

  Scenario: 切分可重現
    Given 同一 seed 與同一語料版本
    When 重複執行 make_subject_split 三次
    Then 三次產出檔案 SHA-256 完全一致

  Scenario: 切分可被獨立稽核腳本驗證
    Given holdout_subjects.csv
    When 第三方執行 verify_no_leakage(train_path, holdout_path)
    Then 回傳 OK 且輸出受試者級審計報告
      And 同時驗證 trial-level 不洩漏（同 subject 的 trials 全部歸同一邊）
```

**INVEST 評分**

| 維度 | 分數 | 註記 |
|------|------|------|
| Independent | 5 | 與 US-E1.02 邏輯獨立 |
| Negotiable | 2 | holdout 比例由 H1 設計已固定 10% |
| Valuable | 5 | 無此則 H1 結論無效 |
| Estimable | 5 | 範圍小、已知工法 |
| Small | 5 | < 0.5 sprint |
| Testable | 5 | 三 Scenario 皆機器可驗 |

**Knowledge 錨點**：[[F25_LEM_Evaluation_Benchmarking]]、[[F24_LEM_Post_Pretraining_Deployment]]、step8 §IN-Scope Design

**依賴**：US-E1.01
**下游**：US-E2.*（所有預訓練）、US-E3.*（所有評估）

---

### Epic 2（E2）— Foundation Model Training

---

#### US-E2.01 — 音素起始感知遮罩損失（L_mask）

**敘事**
作為 **P2**，
我想要 **在 Transformer encoder 上實作 phoneme-onset-aware masked spectrogram modeling，以遮罩比例 r ∈ [0.4, 0.6] 隨機抹除音素起始點附近 ±50 ms 視窗**，
以便 **預訓練目標 (i) L_mask 能被獨立執行並監看其損失曲線**。

**Gherkin 驗收條件**

```gherkin
Feature: L_mask 損失模組
  Scenario: 遮罩位置以音素起始為錨
    Given 一個 batch 的 (eeg, phoneme_onsets) 對
    When 執行 mask_strategy(eeg, phoneme_onsets, ratio=0.5)
    Then 被遮罩 token 中 ≥ 80% 落在 phoneme onset ±50 ms 內

  Scenario: L_mask 單獨可訓
    Given 10K 樣本子集 + 僅啟用 L_mask
    When 訓練 5 個 epoch
    Then training loss 單調下降率（slope < 0）
      And validation loss 於最後 1 epoch 內變動 < 5%
```

**INVEST 評分**

| 維度 | 分數 | 註記 |
|------|------|------|
| Independent | 3 | 與 US-E2.02 / US-E2.03 共用骨幹但可單獨訓練 |
| Negotiable | 4 | r 值、視窗寬度可協商 |
| Valuable | 5 | 預訓練目標 (i) 直接交付物 |
| Estimable | 4 | 已知配方（MAE/BEiT 系譜） |
| Small | 4 | 約 1 sprint |
| Testable | 5 | 兩 Scenario 皆定量 |

**Knowledge 錨點**：[[P137_MAE]]、[[P135_LaBraM]]、[[F22_LEM_Pretraining_Objective]] §Theme 3、[[P126_CoMET]]

**依賴**：US-E1.02、US-E2.04（骨幹）
**下游**：US-E2.05（三損失聯合）

---

#### US-E2.02 — 受試者對抗損失與 GRL 排程（L_subj-adv）

**敘事**
作為 **P2**，
我想要 **gradient reversal layer (GRL) + subject classifier 之對抗式域不變損失，並以線性 warmup（前 20% 訓練）排程係數 λ**，
以便 **預訓練目標 (ii) L_subj-adv 能穩定訓練而不崩壞表徵**。

**Gherkin 驗收條件**

```gherkin
Feature: 受試者對抗損失
  Background:
    Given 預訓練集涵蓋 ≥ 280 個受試者（350 × 80% train）

  Scenario: GRL 排程正確
    Given λ_max = 1.0、warmup_steps = total_steps × 0.20
    When 取樣 100 個 training step 的當前 λ
    Then λ 於 step <= warmup_steps 為線性、之後恆為 λ_max
      And step=0 時 λ ≈ 0

  Scenario: 對抗訓練未崩壞表徵
    Given 訓練至 50% 進度
    When 評估 frozen embedding 於 held-out 受試者上的 retrieval rank
    Then mean rank 較訓練初期改善 ≥ 10%（表徵尚有判別力）

  Scenario: 不穩定退路自動觸發
    Given subject classifier accuracy 於連續 5 個 eval step 高於 0.85
    When monitor_grl_health() 觸發
    Then 自動切換至 DANN-lite 並寫入 log，不中斷訓練
```

**INVEST 評分**

| 維度 | 分數 | 註記 |
|------|------|------|
| Independent | 3 | 與 US-E2.01 / US-E2.03 共用骨幹 |
| Negotiable | 4 | warmup 比例、λ_max、退路策略 |
| Valuable | 5 | 預訓練目標 (ii) 直接交付物 |
| Estimable | 3 | GRL 不穩定性帶來 ±0.5 sprint |
| Small | 3 | 約 1.5 sprint（含退路機制） |
| Testable | 5 | 三 Scenario 皆定量 |

**Knowledge 錨點**：[[P144_NeuroLM]]、step8 §Risk R2、[[F23_LEM_Channel_Flexibility]]

**依賴**：US-E2.04（骨幹）
**下游**：US-E2.05、US-E3.03（消融）

---

#### US-E2.03 — EEG-文本對比對齊損失（L_text-CL）

**敘事**
作為 **P2**，
我想要 **CLIP 風格之 EEG-文本對比損失，文本側使用凍結之多語言 sentence encoder**，
以便 **預訓練目標 (iii) L_text-CL 能將 EEG 嵌入空間錨定至共享語言空間，並支援零樣本檢索**。

**Gherkin 驗收條件**

```gherkin
Feature: EEG-Text 對比對齊
  Scenario: 文本編碼器凍結
    Given 多語言 sentence encoder（如 mE5、LaBSE）
    When 跑訓練 100 個 step
    Then text encoder 之參數梯度 norm == 0

  Scenario: 對齊有效性
    Given 訓練至 50% 進度
    When 於 1K 對 (eeg, text) held-out 對上計算 Recall@10
    Then Recall@10 ≥ 隨機基準（0.01）× 5

  Scenario: 多語言皆覆蓋
    Given 6 語料涵蓋 en/zh/fa/ar
    When 統計 batch 內語言分布
    Then 每個 batch 至少含 2 種語言
      And 訓練全程任一語言比例介於 [10%, 60%]
```

**INVEST 評分**

| 維度 | 分數 | 註記 |
|------|------|------|
| Independent | 4 | 文本側獨立、共用骨幹 |
| Negotiable | 4 | 文本編碼器選型 |
| Valuable | 5 | 預訓練目標 (iii) 直接交付物 |
| Estimable | 4 | CLIP 配方成熟 |
| Small | 4 | 約 1 sprint |
| Testable | 5 | 三 Scenario 皆定量 |

**Knowledge 錨點**：[[A08_LEM_Cross_Domain_Import]]、[[P167_CEBRA]]、[[P80_AudioPaLM]]、[[P114_BENDR]]

**依賴**：US-E2.04
**下游**：US-E2.05

---

#### US-E2.04 — Spatio-Temporal Transformer 骨幹

> ⚠️ **升級為 Use Case 候選**（INVEST 中 Small = 2）。本 Story 規模偏大（~150M 參數骨幹 + criss-cross attention + rotary + variable-channel adapter），建議於下游 Step 2/3 拆為：UC-Backbone-Forward、UC-Channel-Adapter、UC-Position-Encoding。本步驟先以單一大 Story 列出，並記入升級候選。

**敘事**
作為 **P2**，
我想要 **一個 ~150M 參數的 Spatio-Temporal Transformer encoder，採 criss-cross attention + rotary position embeddings + variable-channel adapter**，
以便 **三個損失（US-E2.01/02/03）共享一個可前向的骨幹**。

**Gherkin 驗收條件**

```gherkin
Feature: Transformer 骨幹
  Scenario: 處理可變通道
    Given batch 內混合 16/23/64/128 ch 樣本
    When 執行 backbone.forward(batch)
    Then 不丟出 shape error
      And 各通道 attention 之 entropy 標準差 ≤ 0.3（適度均衡）

  Scenario: 參數量
    Given 預設配置
    When count_parameters(backbone)
    Then 介於 [140M, 160M]

  Scenario: 記憶體預算
    Given seq_len=2048、64 ch、batch=16、FlashAttention-3 啟用
    When 於 H100 80GB 跑一次 forward + backward
    Then peak memory < 70 GB
```

**INVEST 評分**

| 維度 | 分數 | 註記 |
|------|------|------|
| Independent | 5 | 純運算，與資料、損失皆解耦 |
| Negotiable | 3 | 參數量、attention 變體可協商 |
| Valuable | 5 | 所有預訓練/微調共享 |
| Estimable | 3 | 大型工程，~2 sprint |
| Small | **2** | 規模過大 → 觸發升級為 Use Case |
| Testable | 4 | 三 Scenario 大致可機器驗證 |

**Knowledge 錨點**：[[P123_CBraMod]]、[[P116_BIOT]]、[[F26_LEM_Backbone_Architecture]]、[[F23_LEM_Channel_Flexibility]]

**依賴**：無（純架構）
**下游**：US-E2.01/02/03/05、US-E3.*

---

#### US-E2.05 — 三目標聯合最佳化器

**敘事**
作為 **P2**，
我想要 **將 L_mask + L_subj-adv + L_text-CL 三項損失加權聯合最佳化（L_total = αL_mask + βL_adv + γL_text，含 GRL warmup）**，
以便 **能在單一前向中同時推進三個預訓練目標，並於計算預算（3000 H100h）內完成主要運行**。

**Gherkin 驗收條件**

```gherkin
Feature: 三目標聯合預訓練
  Background:
    Given US-E2.01/02/03/04 已通過驗收

  Scenario: 三損失同時下降（RQ1 可行性）
    Given 啟用 L_total 訓練 main run
    When 觀察最後 20% 訓練窗口
    Then 三項損失各自震盪幅度 < 10%
      And L_total 於最後 5K steps 之相對變化 < 2%

  Scenario: 預算守門
    Given 主要運行已耗用 H100 小時數
    When budget_guard.check() 於每個 epoch 結束時觸發
    Then 若預估超出 700 H100h，自動 early-stop 並保存最新 checkpoint
      And 寫入 run_card.json 標記 stopped_reason="budget"

  Scenario: 三次運行可重入
    Given 已完成 run_1 (debug)、run_2 (main)、run_3 (ablation seed)
    When 由 launcher 啟動任一 run
    Then 從正確 git SHA + config hash 載入並驗證一致性
      And 任一 run 中斷可從最後 checkpoint 續訓而不損失 metrics
```

**INVEST 評分**

| 維度 | 分數 | 註記 |
|------|------|------|
| Independent | 2 | 依賴 US-E2.01–04 全部 |
| Negotiable | 4 | α/β/γ 權重、early-stop 策略可協商 |
| Valuable | 5 | 直接對應 RQ1 答案與 H1 的前提 |
| Estimable | 3 | 含一次架構除錯運行，±1 sprint |
| Small | 3 | 約 2 sprint |
| Testable | 5 | 三 Scenario 含量化門檻 |

**Knowledge 錨點**：[[F22_LEM_Pretraining_Objective]]、[[P126_CoMET]]、[[P147_REVE]]、step8 §RQ1、Risk R3

**依賴**：US-E2.01、US-E2.02、US-E2.03、US-E2.04
**下游**：US-E3.*

---

### Epic 3（E3）— Evaluation & Benchmark Harness

---

#### US-E3.01 — Held-out 受試者微調與主結果（H1 / RQ2）

**敘事**
作為 **P1（外部研究者）**，
我想要 **可在單一 A100 上於 held-out 10% 受試者上 fine-tune SAPL-EEG 並輸出 BLEU-1/2/4 + Acc + retrieval rank**，
以便 **驗證 H1：SAPL-EEG 跨受試者開放詞彙 BLEU-1 較最佳基準高 ≥ 4 pp**。

**Gherkin 驗收條件**

```gherkin
Feature: Held-out 微調與主結果
  Scenario: 三語料主結果
    Given SAPL-EEG 預訓練 checkpoint
      And held-out 切分（US-E1.03）
    When 對 Chisco / Thinking-Out-Loud / 3M-CPSEED 各跑 fine-tune
    Then 各語料皆輸出 BLEU-1/2/4、Acc_norm、mean_rank
      And 三語料平均 BLEU-1 紀錄於 main_results.json

  Scenario: H1 統計檢定
    Given main_results.json + 六個基準同樣協定下之結果
    When 執行 permutation_test_with_bonferroni(alpha=0.05, n_baselines=5)
    Then 輸出 p_value、95% bootstrap CI、effect_size_pp
      And 若 effect_size_pp ≥ 4 且 p < 0.01 → H1 接受
      And 否則 H1 拒絕並進入 Risk R5 之「負面結果」框架

  Scenario: 公平基準重訓
    Given LaBraM-FT / NeuroLM-FT / CBraMod-FT / DeWave / EEG2TEXT
    When 於相同 1.5M 聯集上以原作者公開超參數重訓
    Then 各基準產出 baseline_results.json
      And 若重訓數字較原論文低 > 2 pp，自動產出 footnote 草稿
```

**INVEST 評分**

| 維度 | 分數 | 註記 |
|------|------|------|
| Independent | 2 | 依賴 E1 全部 + E2 全部 |
| Negotiable | 2 | 主結果定義由 H1 鎖死 |
| Valuable | 5 | 整篇論文的主交付 |
| Estimable | 3 | 基準重訓不確定性（Risk R4） |
| Small | 3 | 約 2 sprint |
| Testable | 5 | 三 Scenario 完全機器可驗 |

**Knowledge 錨點**：[[F24_LEM_Post_Pretraining_Deployment]]、[[F25_LEM_Evaluation_Benchmarking]]、step8 §H1 / RQ2 / Risk R4 / R5

**依賴**：US-E1.03、US-E2.05、US-E3.02（基準重訓）
**下游**：US-E3.03（消融）、US-E3.05（檢查點釋出）

---

#### US-E3.02 — 公平基準重訓

**敘事**
作為 **P4（同儕審稿者）**，
我想要 **LaBraM-FT / NeuroLM-FT / CBraMod-FT / DeWave / EEG2TEXT / EEGNet-Transformer-from-scratch 於相同 1.5M 聯集上以一致協定重訓**，
以便 **H1 比較不被「資料規模差異」干擾，且可在審稿回覆中明確說明 footnote**。

**Gherkin 驗收條件**

```gherkin
Feature: 公平基準重訓
  Scenario: 六基準各自完成重訓
    Given 各基準官方程式碼倉庫 + 公開超參數
    When 於同一 1.5M 聯集 + 同一 held-out 切分上重訓
    Then 各基準產出 checkpoint + run_card.json
      And run_card 含 git SHA、config hash、wall_clock_hours

  Scenario: 與原論文數字交叉比對
    Given 各基準原論文報告的 in-domain 指標
    When 用相同 in-domain test 切分評估
    Then 若差距 > 2 pp，自動觸發 reproducibility_alert
      And 附議寄信原作者之 email 草稿

  Scenario: 基準 codebook 缺失退路
    Given DeWave codebooks 部分未開源
    When loader 偵測缺檔
    Then 切換至原作者公開的 reduced 版本並標註 "partial-codebook"
      And 於 footnote 草稿明列影響範圍
```

**INVEST 評分**

| 維度 | 分數 | 註記 |
|------|------|------|
| Independent | 3 | 與 SAPL-EEG 訓練平行可進行 |
| Negotiable | 3 | 部分基準（DeWave）可依授權狀況協商 |
| Valuable | 5 | 缺則主結果無比較對象 |
| Estimable | 3 | 六基準工程量不對稱 |
| Small | 3 | 約 2 sprint |
| Testable | 4 | 部分依賴外部 reproducibility |

**Knowledge 錨點**：[[P135_LaBraM]]、[[P144_NeuroLM]]、[[P123_CBraMod]]、step8 §Risk R4

**依賴**：US-E1.01、US-E1.03
**下游**：US-E3.01

---

#### US-E3.03 — Leave-One-Objective-Out 消融（H2 / RQ3）

**敘事**
作為 **P2**，
我想要 **三組消融運行：no-L_mask、no-L_adv、no-L_text，皆於相同骨幹與切分上重訓並評估**，
以便 **回答 RQ3：三項預訓練目標哪一項對跨受試者增益貢獻最大；並做為 H2 之三因子 ANOVA 輸入**。

**Gherkin 驗收條件**

```gherkin
Feature: 留一目標消融
  Scenario: 三個消融版本完成訓練
    Given 完整 SAPL-EEG 已收斂
    When 啟動 ablation suite（α=0 / β=0 / γ=0 三組）
    Then 三組皆產出 checkpoint 並在相同 held-out 切分上完成 fine-tune

  Scenario: H2 統計檢定
    Given ablation_results.json
    When 執行 three_way_anova(random_effect="subject")
    Then 輸出 partial η² + 計畫對比 p_values
      And 若任一消融較完整模型降 ≥ 2 pp BLEU-1 → H2 接受

  Scenario: 預算內可完成
    Given 主運行已用 ~700 H100h
    When 三組消融用 50% 訓練樣本＋ informed defaults 訓練
    Then 三組合計 ≤ 700 H100h
```

**INVEST 評分**

| 維度 | 分數 | 註記 |
|------|------|------|
| Independent | 2 | 依賴 US-E2.05 |
| Negotiable | 3 | 50% 樣本是預算妥協，可協商 |
| Valuable | 5 | 直接交付 RQ3 / H2 |
| Estimable | 3 | 三組×預算極限 |
| Small | 3 | 約 2 sprint |
| Testable | 5 | 三 Scenario 量化 |

**Knowledge 錨點**：[[F22_LEM_Pretraining_Objective]] §Theme 1+3 hybrid、step8 §H2、§Risk R3

**依賴**：US-E2.05、US-E1.03
**下游**：US-E3.05（檢查點 + 模型卡）

---

#### US-E3.04 — BCI-IV-2a / TUH 泛化評估（H3 / RQ4）

**敘事**
作為 **P3（LEM 基準維護者）**，
我想要 **SAPL-EEG 於 BCI Competition IV-2a 運動想像 + TUH 異常 EEG 上以 LaBraM/CBraMod 相同協定評估**，
以便 **驗證 H3：語音對齊預訓練不犧牲通用 EEG 能力（±2 pp 等效）；並可直接整合進 Brain4FMs 2026 標準切分**。

**Gherkin 驗收條件**

```gherkin
Feature: 泛化基準評估
  Scenario: BCI-IV-2a 評估
    Given SAPL-EEG checkpoint
    When 於 BCI-IV-2a 之 LOSO 協定上 fine-tune + 評估
    Then 輸出 accuracy 與 95% CI
      And 與 LaBraM/CBraMod 相比 |Δ| ≤ 2 pp 比例 ≥ 80%（TOST）

  Scenario: TUH 異常 EEG 評估
    Given 同 checkpoint
    When 於 TUH abnormal-EEG 評估
    Then 輸出 macro-F1 與 95% CI
      And TOST 等效檢定通過

  Scenario: Brain4FMs 介面相容
    Given Brain4FMs 2026 之 evaluation harness API
    When 將 SAPL-EEG 結果以 JSON 提交
    Then 通過 schema 驗證
      And 結果出現在標準排行榜
```

**INVEST 評分**

| 維度 | 分數 | 註記 |
|------|------|------|
| Independent | 3 | 與 E3.01 平行 |
| Negotiable | 3 | 是否同時跑 LOSO + held-out 可協商 |
| Valuable | 4 | 對應 P3 / H3，但非主結果 |
| Estimable | 4 | Brain4FMs 已有 harness |
| Small | 4 | < 1 sprint |
| Testable | 5 | 三 Scenario 量化 |

**Knowledge 錨點**：[[P118_Brain4FMs]]、step8 §H3 / RQ4

**依賴**：US-E2.05
**下游**：US-E3.05

---

#### US-E3.05 — 預訓練檢查點與模型卡釋出

**敘事**
作為 **P1（外部語音 BCI 研究者）**，
我想要 **下載 SAPL-EEG 預訓練 checkpoint 與一份 reproducible 模型卡（含資料版本、損失權重、評估指標、引用 BibTeX）**，
以便 **能在自家小語料上 fine-tune 並引用本作品，且能被審稿者驗證**。

**Gherkin 驗收條件**

```gherkin
Feature: Checkpoint + Model Card 釋出
  Scenario: 檢查點可下載
    Given Zenodo / HuggingFace 倉庫
    When 任意第三方執行 download_sapl_eeg()
    Then 取得 model.safetensors + tokenizer + config
      And SHA-256 與 release_notes 對應

  Scenario: 模型卡資訊完整
    Given model_card.md
    When 自動驗證腳本掃描
    Then 含「training data inventory」「license」「intended use」
      And 「limitations」「ablation summary」「BibTeX」
      And 不存在 placeholder 文字（如 "TBD"、"FIXME"）

  Scenario: 1-line fine-tune 範例可跑
    Given quickstart.ipynb
    When 在乾淨 colab 環境執行
    Then 5 分鐘內完成最小 fine-tune 並印出非零 BLEU-1
```

**INVEST 評分**

| 維度 | 分數 | 註記 |
|------|------|------|
| Independent | 2 | 依賴 US-E3.01/03/04 全部 |
| Negotiable | 4 | 託管平台、檔案格式可協商 |
| Valuable | 5 | 直接交付 P1（外部研究者）價值 |
| Estimable | 4 | 範圍清楚 |
| Small | 4 | ~1 sprint |
| Testable | 5 | 三 Scenario 量化 |

**Knowledge 錨點**：[[F24_LEM_Post_Pretraining_Deployment]]、[[B04_LEM_system]] §7a

**依賴**：US-E3.01、US-E3.03、US-E3.04
**下游**：論文寫作（E4，非本步驟範圍）

---

## 4. Story Map 一覽

```
Persona            Epic                       Stories                                  Critical Path
─────────────────  ─────────────────────────  ───────────────────────────────────────  ──────────────
P2 / P4            E1 Data Pipeline           US-E1.01 ─► US-E1.02 ─► US-E1.03         ●
P2                 E2 Foundation Training     US-E2.04 ─┬─► US-E2.01 ─┐                ●
                                                       ├─► US-E2.02 ─┤                ●
                                                       └─► US-E2.03 ─┴─► US-E2.05      ●
P1 / P3 / P4       E3 Eval & Benchmark        US-E3.02 ─► US-E3.01 ─┐                  ●
                                              US-E2.05 ─► US-E3.03 ─┼─► US-E3.05       ●
                                              US-E2.05 ─► US-E3.04 ─┘
```

關鍵路徑（critical path）：US-E1.01 → US-E1.02 → US-E2.05 → US-E3.01 → US-E3.05
（任一前序若延遲將整體後推，與 Step 0 Agile Seed 一致）

---

## 5. INVEST 評分總表

| Story | I | N | V | E | S | T | 平均 | 風險旗標 |
|-------|---|---|---|---|---|---|------|---------|
| US-E1.01 | 4 | 3 | 5 | 4 | 3 | 5 | 4.0 | — |
| US-E1.02 | 3 | 4 | 5 | 3 | 4 | 5 | 4.0 | Risk R1 |
| US-E1.03 | 5 | 2 | 5 | 5 | 5 | 5 | 4.5 | — |
| US-E2.01 | 3 | 4 | 5 | 4 | 4 | 5 | 4.2 | — |
| US-E2.02 | 3 | 4 | 5 | 3 | 3 | 5 | 3.8 | Risk R2 |
| US-E2.03 | 4 | 4 | 5 | 4 | 4 | 5 | 4.3 | — |
| **US-E2.04** | 5 | 3 | 5 | 3 | **2** | 4 | 3.7 | ⚠️ 升級為 Use Case |
| US-E2.05 | 2 | 4 | 5 | 3 | 3 | 5 | 3.7 | Risk R3 |
| US-E3.01 | 2 | 2 | 5 | 3 | 3 | 5 | 3.3 | Risk R4 / R5 |
| US-E3.02 | 3 | 3 | 5 | 3 | 3 | 4 | 3.5 | Risk R4 |
| US-E3.03 | 2 | 3 | 5 | 3 | 3 | 5 | 3.5 | Risk R3 |
| US-E3.04 | 3 | 3 | 4 | 4 | 4 | 5 | 3.8 | — |
| US-E3.05 | 2 | 4 | 5 | 4 | 4 | 5 | 4.0 | — |

**評分判讀規則**
- 任一維度 ≤ 2 → 觸發升級為 Use Case 規格（本步驟僅標記，實際拆分於 Step 2/3）
- US-E2.04 的 Small=2 已標記升級候選（見該 Story 上方框示警示）
- US-E3.01 的 Independent=2 與 Negotiable=2 屬「主結果」必然耦合，非缺陷，於依賴鏈中接受

---

## 6. 自我掃描備註（Step 1 — 2026-05-24）

本步驟所有領域聲明皆已錨定至 step0_knowledge_anchors.md 之保留 35 張卡片，未引入 step0 範圍外的概念：

- Persona 定義錨定至 [[B04_LEM_system]] §7a + step8 §Population + step0 §一末段
- Epic 三大分劃直接沿用 step0 Agile Seed 之 E1/E2/E3，並嫁接 DDD Seed 之三 Bounded Context
- 各 Story 之損失設計、骨幹選擇、評估指標皆有對應 Knowledge 錨點
- Gherkin Scenario 之量化門檻全部源自 step8（4 pp、2 pp、±2 pp、10%、80%、3000 H100h 等）
- Risk R1–R5 之追溯標記於對應 Story 之風險旗標欄

**結論**：Step 1 未產生 L1-missing 論述。`_unsupported_claims.md` 無新增條目。

---

## 7. 下游交接（Hand-off）

| 下游步驟 | 預期使用本步驟之輸出 |
|---------|--------------------|
| Step 2（INVEST 重審 / Use Case 升級） | US-E2.04 升級為 Use Case；US-E3.01 拆 Persona×Corpus 矩陣 |
| Step 3（DDD 詳設） | Story → Aggregate Root：Data Pipeline / Trainer / Evaluator |
| Step 5（DevOps 策略） | Story → CI gate：split leakage check、GRL health monitor、budget guard |
| Step 6（Sprint Plan） | Story → 26 sprint × 3 epic 排程 |

---

**檔案**：`step1_user_stories.md`
**下一步**：Step 2 — INVEST 重審與 Use Case 規格升級（聚焦 US-E2.04）
