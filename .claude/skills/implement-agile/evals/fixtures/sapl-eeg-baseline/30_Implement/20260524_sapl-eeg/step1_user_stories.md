# Step 1 — User Stories（使用者故事）+ BDD + INVEST（SAPL-EEG）

> **上游來源**：`step0_three_dim_decomposition.md`（功能需求段）+ `step0_knowledge_anchors.md`（35 張保留卡片）
> **Knowledge 鎖定**：`20_Knowledge/40-Body/B04_LEM_system.md` 及其遞移引用
> **日期**：2026-05-24
> **產出語言**：繁體中文（Rule 6）

本檔案將 Step 0 功能需求段中可識別之 8 項候選功能轉為 8 個 User Story（使用者故事），每個皆附 Given-When-Then（簡稱 Gherkin / BDD）驗收條件與 INVEST 評分。**S ≤ 2 或 E ≤ 2 之 Story 已升級為 Use Case（使用案例），詳見 `step1_use_cases.md`。**

主要使用者錨定至 [[B04_LEM_system]] §7a 所述之**非侵入式語音 BCI 研究者**（以下簡稱「語音 BCI 研究者」）；次要使用者錨定至 [[F25_LEM_Evaluation_Benchmarking]] 所述之 **LEM 基準維護者**（以 [[P118_Brain4FMs]] 團隊為代表）。

---

## Story 索引

| # | 標題 | S | E | 升級為 UC？ |
|---|------|---|---|--------------|
| 1 | 統一 6 語料為 SAPL-EEG 預訓練張量集 | 2 | 3 | ✅ UC-1 |
| 2 | 三目標聯合預訓練 SAPL-EEG ~150M 骨幹 | 1 | 2 | ✅ UC-2 |
| 3 | 通道彈性 adapter 處理 16/23/64/128 ch 異質性 | 3 | 3 | ✕ |
| 4 | 發佈可微調之 SAPL-EEG 檢查點 | 4 | 4 | ✕ |
| 5 | 跨受試者開放詞彙 BLEU-1 主結果評估 | 3 | 3 | ✕ |
| 6 | 三目標 vs 留一目標消融證據產出 | 2 | 3 | ✅ UC-6 |
| 7 | BCI-IV-2a / TUH 泛化結果與 Brain4FMs 切分相容 | 3 | 3 | ✕ |
| 8 | GRL 對抗損失排程穩定化與監控告警 | 3 | 2 | ✅ UC-8 |

**統計**：8 個 Story，其中 4 個（Story 1 / 2 / 6 / 8）因 S ≤ 2 或 E ≤ 2 升級為 Use Case。

---

## Story 1：統一 6 語料為 SAPL-EEG 預訓練張量集

**身為**（As a）[[B04_LEM_system]] §7a 所述之語音 BCI 研究者，
**我想要**（I want to）從 6 個公開 EEG 語料（含 [[P152_TUEG]] 在內）下載 raw 訊號並產出單一規範化預訓練張量集（256 Hz、64 ch 對齊、subject-level split、phoneme-onset 標註），
**以便於**（so that）解決 [[F20_LEM_Pretraining_Data_Engineering]] 所述「多源資料配比 × 規模 × ablation 缺席」核心病灶，使後續三目標聯合預訓練得以在 1.5M 樣本聯集上展開。

### 驗收條件（Acceptance Criteria）

**Scenario 1**：6 語料合一張量集成功產出
- **Given**（假設）6 個來源語料 raw 檔已下載到本機儲存且 metadata.json 已生成
- **When**（當）研究者觸發 `unify_corpora` 流水線
- **Then**（則）系統於 ≤ 72 小時內產出單一 HDF5/WebDataset 張量集，含 `sampling_rate=256`、`n_channels=64`、`n_samples ≥ 1.5e6`、`phoneme_onset` 欄位 coverage ≥ 90%
- **And** 產出 `split_manifest.json` 含 `train/val/test` 三段且彼此 `subject_id` 不重疊（subject-level split 防洩漏）

**Scenario 2**：強制對齊 confidence 過低之 segment 處理
- **Given** 一段 EEG segment 之 Whisper-Forced-Aligner 對齊 confidence < 0.7
- **When** unify 流水線處理該 segment
- **Then** 該 segment 在張量集中 `low_align_conf` 旗標為 `true`
- **And** 不被完全丟棄（採低權重採樣，符合 [[L04_LEM_Eval_Pretraining_Feedback_Failure]] 之「避免回饋線斷裂」原則）

#### INVEST 評分

| 維度 | 分數 (0-5) | 理由 |
|------|------------|------|
| I (Independent) | 4 | 僅依賴 raw 語料下載；與下游模型訓練解耦（derived from [[F20_LEM_Pretraining_Data_Engineering]]） |
| N (Negotiable)  | 4 | 資料格式可選 HDF5 / WebDataset / Arrow；對齊器可選 Whisper-Forced-Aligner / MFA |
| V (Valuable)    | 4 | 量化價值錨定（1.5M 樣本聯集規模，解 [[F20]] 「多源配比缺席」） |
| E (Estimable)   | 3 | 6 語料中 [[P152_TUEG]] 及部分有歷史經驗；部分首次處理 → 中度變異 |
| S (Small)       | 2 | **超過 2 週**：強制對齊 + IRB 確認 + subject-level split 防洩漏 → **觸發 Use Case 升級（UC-1）** |
| T (Testable)    | 4 | Gherkin 可寫；單元測試可檢驗形狀、dtype、subject 不重疊 |

**結論**：S=2 → 升級至 `step1_use_cases.md` UC-1。

---

## Story 2：三目標聯合預訓練 SAPL-EEG ~150M 骨幹

**身為**（As a）[[B04_LEM_system]] §7a 所述之語音 BCI 研究者，
**我想要**（I want to）在統一張量集上以 L_mask（音素起始感知遮罩）+ L_subj-adv（受試者對抗，GRL）+ L_text-CL（EEG-文本對比）三目標聯合預訓練 ~150M 參數 Spatio-Temporal Transformer 骨幹，
**以便於**（so that）回答 [[F22_LEM_Pretraining_Objective]] 五範式分化中「語音感知與跨受試者不變性能否同時透過 SSL 達成」之尚未被回答的方法學問題，並修復 [[L04_LEM_Eval_Pretraining_Feedback_Failure]] 回饋線 #1。

### 驗收條件（Acceptance Criteria）

**Scenario 1**：三目標聯合主結果運行收斂
- **Given** Story 1 之張量集已就緒、4×H100 節點可用、Story 8 之 GRL 排程器已配置
- **When** 研究者觸發 `pretrain_sapl_eeg --objective all3 --budget 700h`
- **Then** 訓練於 ≤ 700 H100 小時內完成 ≥ 1 個 epoch
- **And** 三損失曲線（L_mask / L_subj-adv / L_text-CL）皆未爆炸（梯度 norm 維持有限、無 NaN）
- **And** 最終檢查點檔（含 weights + tokenizer + config）寫入 `checkpoints/sapl_eeg_main/`

**Scenario 2**：對抗損失梯度衝突偵測
- **Given** 預訓練進行中
- **When** L_subj-adv 之 GRL 梯度與 L_mask 梯度餘弦相似度 < -0.5 連續 ≥ 100 step
- **Then** 系統發出告警事件 `grl_conflict_detected` 並暫停訓練
- **And** 排程器（[[P144_NeuroLM]] 啟發之預熱策略）自動降低 GRL 權重 λ 並續訓

#### INVEST 評分

| 維度 | 分數 (0-5) | 理由 |
|------|------------|------|
| I (Independent) | 2 | 強依賴 Story 1（資料）、Story 3（通道 adapter）、Story 8（GRL 排程）；無上游無法啟動 |
| N (Negotiable)  | 3 | 骨幹細節（criss-cross attention vs 純 vanilla）尚可協商，但三目標組合本身是 IN-scope 命題 |
| V (Valuable)    | 5 | 直接回答 [[F22]] 之核心未答方法學問題；對應假說 H1 之 BLEU-1 ≥ 4 pp 增益（量化目標明確） |
| E (Estimable)   | 2 | **GRL 訓練不穩定（[[P144_NeuroLM]] 既有先例）、150M 規模於聯集無先例 → 預訓練本身有高度未知**，**觸發 Use Case 升級** |
| S (Small)       | 1 | **單一 700 H100h 運行已是 4+ sprint；含主結果 + 消融共 3 運行**：明顯為 epic-scale → **觸發 Use Case 升級（UC-2）** |
| T (Testable)    | 3 | 收斂可測（loss 曲線、checkpoint 存在）；但「最終價值」要等 Story 5 微調後評估 |

**結論**：S=1、E=2 → 升級至 `step1_use_cases.md` UC-2。

---

## Story 3：通道彈性 adapter 處理 16/23/64/128 ch 異質性

**身為**（As a）[[B04_LEM_system]] §7a 所述之語音 BCI 研究者，
**我想要**（I want to）有一個可變通道 adapter 模組，將 16 / 23 / 64 / 128 ch 異質輸入統一映射至骨幹之內部表示，
**以便於**（so that）達成 [[F23_LEM_Channel_Flexibility]] 之 setup-agnostic 部署目標（同一骨幹覆蓋 6 個語料異質硬體規格，避免每語料一個模型分支）。

### 驗收條件（Acceptance Criteria）

**Scenario 1**：四種通道規格皆可前向通過
- **Given** SAPL-EEG 骨幹載入完成、adapter 配置採 [[P124_Channel-as-Sentence_Tokenization]] 方案
- **When** 同一 batch 含 16 / 23 / 64 / 128 ch 四種規格之 segment（padded with channel-mask）
- **Then** 骨幹前向回傳之 embedding 形狀為 `[B, T, D]`，且其中 `D` 不因輸入通道數而改變
- **And** 通道遺失之位置（mask=0）之梯度貢獻為 0（單元測試驗證）

**Scenario 2**：對照組（4D 物理位置編碼）切換可行
- **Given** adapter 之 `--channel-encoding` 設為 `4d_physical`（[[P113_4D_Physical_Positional_Encoding]] 對照方案）
- **When** 同一 batch 再次前向
- **Then** 模型可載入並完成前向，且對照組 embedding 與主方案 embedding 有可測量之差異（cosine < 0.95）

#### INVEST 評分

| 維度 | 分數 (0-5) | 理由 |
|------|------------|------|
| I (Independent) | 3 | 與骨幹耦合（Story 2 需要它）但 adapter 自身可獨立開發 + mock 骨幹測試 |
| N (Negotiable)  | 4 | 多方案可選：channel-as-sentence vs 4D-positional vs spatial interpolation |
| V (Valuable)    | 4 | 量化價值錨定（覆蓋 6 語料 4 種規格，避免分支模型，符合 [[F23]] setup-agnostic 目標） |
| E (Estimable)   | 3 | [[P116_BIOT]] / [[P124]] 既有參考實作，工程不確定性中度 |
| S (Small)       | 3 | 1 sprint 可完成 v1；後續整合（隨 Story 2）為其他 sprint 工作 |
| T (Testable)    | 4 | Gherkin 可寫；形狀、mask 梯度、對照方案差異皆可單元測試 |

**結論**：S=3、E=3 → **不升級**，保留為 User Story。

---

## Story 4：發佈可微調之 SAPL-EEG 檢查點

**身為**（As a）[[B04_LEM_system]] §7a 所述之語音 BCI 研究者（次要：其他研究團隊之 LEM 用戶），
**我想要**（I want to）將預訓練完成之 SAPL-EEG 檢查點（weights + tokenizer + config + load_pretrained 範例腳本）發佈至公開模型 hub（如 HuggingFace），
**以便於**（so that）達成 [[F24_LEM_Post_Pretraining_Deployment]] 之 setup-agnostic 部署目標，讓其他團隊可於自家語音解碼任務上 fine-tune（降低重現門檻）。

### 驗收條件（Acceptance Criteria）

**Scenario 1**：發佈完整可重現
- **Given** Story 2 主結果檢查點已產出且通過 Story 5 主結果驗證
- **When** 研究者觸發 `release_checkpoint` 操作
- **Then** 公開 hub 上之 repo 含三檔：`pytorch_model.bin`（或 safetensors）、`config.json`、`fine_tune_example.py`
- **And** README 含 SHA256 hash、訓練 H100 小時數、預訓練語料清單與授權聲明

**Scenario 2**：第三方一鍵載入測試
- **Given** 公開 hub 上之 repo 已發佈
- **When** 第三方執行 `from_pretrained("sapl-eeg/main")` 並在自家小型語音 EEG 資料集上跑 1 step fine-tune
- **Then** 程式無錯誤完成 1 step
- **And** 載入時間 ≤ 5 分鐘（含下載），fine-tune step 不需修改骨幹原始碼

#### INVEST 評分

| 維度 | 分數 (0-5) | 理由 |
|------|------------|------|
| I (Independent) | 3 | 強依賴 Story 2（檢查點來源）；發佈本身可獨立工程化 |
| N (Negotiable)  | 4 | Hub 可選 HuggingFace / Zenodo / 自架；格式可選 safetensors / pickle |
| V (Valuable)    | 5 | 量化價值錨定（其他團隊一鍵 fine-tune，符合 [[F24]] setup-agnostic 部署目標） |
| E (Estimable)   | 4 | HuggingFace push 工程已成熟，類似交付前例多（derived from [[F24]] + LEM 社群實踐） |
| S (Small)       | 4 | 1 sprint 可完成（含 README、授權、第三方煙霧測試） |
| T (Testable)    | 4 | Gherkin 可寫；第三方一鍵載入可自動化測試（CI 中跑 from_pretrained） |

**結論**：S=4、E=4 → **不升級**，保留為 User Story。

---

## Story 5：跨受試者開放詞彙 BLEU-1 主結果評估

**身為**（As a）[[B04_LEM_system]] §7a 所述之語音 BCI 研究者，
**我想要**（I want to）在 held-out 受試者上微調 SAPL-EEG 並評估開放詞彙 BLEU-1，與 [[P135_LaBraM]] / [[P144_NeuroLM]] / [[P123_CBraMod]] 三基準直接比對，
**以便於**（so that）回答 [[F25_LEM_Evaluation_Benchmarking]] 之核心評估規範並驗證假說 H1（SAPL-EEG BLEU-1 較最佳基準高 ≥ 4 pp）。

### 驗收條件（Acceptance Criteria）

**Scenario 1**：主結果 BLEU-1 達門檻
- **Given** Story 4 之 SAPL-EEG 檢查點已就緒、held-out subject 集已切出（subject-level split）
- **When** 研究者執行 `evaluate --task open_vocab --metric bleu1`
- **Then** 系統回傳之 BLEU-1 數值較三基準（[[P135_LaBraM]] / [[P144_NeuroLM]] / [[P123_CBraMod]]）中之最佳值高 ≥ 4 pp
- **And** 結果含 95% bootstrap CI（n=1000）且 CI 下界仍高於最佳基準

**Scenario 2**：基準復現未達原論文數字之處置
- **Given** [[P135_LaBraM]] 於聯集張量集上微調後 BLEU-1 較其原論文低 ≥ 3 pp
- **When** 評估流水線偵測此差距
- **Then** 結果報告中該基準列含 footnote 標記 `reproduced_below_paper=true` 並列出聯絡原作者之 issue tracker 連結
- **And** 主結果論文段落採取「於本聯集上之復現結果」之保守措辭，不宣稱優於原論文數字

#### INVEST 評分

| 維度 | 分數 (0-5) | 理由 |
|------|------------|------|
| I (Independent) | 3 | 強依賴 Story 4（檢查點）與 Story 1（held-out subject）；評估管線本身可早期開發 |
| N (Negotiable)  | 3 | 主指標 BLEU-1 固定（假說所定），但次要指標（METEOR / WER）可協商 |
| V (Valuable)    | 5 | 直接驗證假說 H1 量化目標（≥ 4 pp），錨定 [[F25_LEM_Evaluation_Benchmarking]] |
| E (Estimable)   | 3 | 評估管線工程量已知；基準復現有變異風險（Scenario 2 已預先納入） |
| S (Small)       | 3 | 1–2 sprint 可完成（評估 + bootstrap CI + 三基準復現）；屬下游微調階段已預留時程 |
| T (Testable)    | 5 | 完全可自動化測試：BLEU-1 計算、CI bootstrap、基準復現差距皆可斷言 |

**結論**：S=3、E=3 → **不升級**，保留為 User Story。

---

## Story 6：三目標 vs 留一目標消融證據產出

**身為**（As a）[[B04_LEM_system]] §7a 所述之語音 BCI 研究者，
**我想要**（I want to）執行三組「留一目標」消融（移除 L_mask、移除 L_subj-adv、移除 L_text-CL）並產出對應 BLEU-1 / 跨受試者標準化準確率對照表，
**以便於**（so that）回答 [[F22_LEM_Pretraining_Objective]] 五範式分化中「三目標各自貢獻多少」之尚未被回答的方法學問題（修補 [[L04_LEM_Eval_Pretraining_Feedback_Failure]] 之回饋 #1）。

### 驗收條件（Acceptance Criteria）

**Scenario 1**：三組消融完成
- **Given** Story 2 主結果已產出、預訓練預算尚剩 ≥ 700 H100h（可拆為 3×~230h 短跑或 1×700h 長跑加上低樣本子集消融）
- **When** 研究者觸發 `ablation --leave-one-out {mask, subj-adv, text-cl}`
- **Then** 系統產出對照表（4 列：full / no-mask / no-adv / no-cl × 多評估指標）
- **And** 每列含 95% bootstrap CI（n=1000）

**Scenario 2**：消融顯示三目標互補
- **Given** 三組留一消融結果已產出
- **When** 比較留一組與 full 組之 BLEU-1
- **Then** 移除 L_subj-adv 之版本之跨受試者 BLEU-1 下降 ≥ 2 pp（驗證對抗損失對跨受試者不變性之貢獻，呼應 [[P144_NeuroLM]] 之 gradient-reversal 設計理由）

#### INVEST 評分

| 維度 | 分數 (0-5) | 理由 |
|------|------------|------|
| I (Independent) | 2 | 必須在 Story 2 主結果穩定後才有對照基準；訓練預算耦合 |
| N (Negotiable)  | 3 | 消融策略（完整重訓 vs 低樣本子集）可協商 |
| V (Valuable)    | 5 | 直接回答 [[F22]] 五範式之未答問題，是本論文第二大貢獻（量化目標明確） |
| E (Estimable)   | 3 | 消融工程已知；H100 預算分配仍含變異（3×230h vs 1×700h+ 子集） |
| S (Small)       | 2 | **3 組消融跑滿尺寸需多 sprint，且預算 R3 限制**：**觸發 Use Case 升級（UC-6）** |
| T (Testable)    | 4 | 對照表 + CI 完全可自動化；Scenario 2 量化目標明確 |

**結論**：S=2 → 升級至 `step1_use_cases.md` UC-6。

---

## Story 7：BCI-IV-2a / TUH 泛化結果與 Brain4FMs 切分相容

**身為**（As a）[[F25_LEM_Evaluation_Benchmarking]] 所述之 LEM 基準維護者（以 [[P118_Brain4FMs]] 團隊為代表），
**我想要**（I want to）取得 SAPL-EEG 於 BCI-IV-2a 與 TUH 兩標準集上之分類 / 偵測結果，且結果採用 [[P118_Brain4FMs]] 2026 標準切分，
**以便於**（so that）將 SAPL-EEG 直接整合進 [[P118_Brain4FMs]] 2026 基準排行榜（無需重做切分，符合 [[F25]] 評估規範）。

### 驗收條件（Acceptance Criteria）

**Scenario 1**：相容切分結果可直接比對
- **Given** Story 4 之 SAPL-EEG 檢查點已就緒、[[P118_Brain4FMs]] 2026 標準切分檔（subject_id 對應）已下載
- **When** 研究者執行 `evaluate --benchmark brain4fms --task {bci_iv_2a, tuh}`
- **Then** 系統回傳之結果 JSON 含 `cohen_kappa`（BCI-IV-2a）與 `event_f1`（TUH）兩項主指標
- **And** 結果之 `subject_id` 欄位與 [[P118_Brain4FMs]] 2026 切分 100% 對應（單元測試斷言）

**Scenario 2**：與其他 LEM 基線在同切分上比對
- **Given** 相容切分結果已產出，[[P135_LaBraM]] / [[P123_CBraMod]] / [[P144_NeuroLM]] 於同切分上之結果也已收集
- **When** 產出比較表
- **Then** SAPL-EEG 於 BCI-IV-2a Cohen's κ 較最佳 LEM 基線高 ≥ 2 pp（次要結果，非假說 H1 主結果但屬合理外推）

#### INVEST 評分

| 維度 | 分數 (0-5) | 理由 |
|------|------------|------|
| I (Independent) | 4 | 強依賴 Story 4（檢查點）；切分檔由 [[P118_Brain4FMs]] 提供，不必自製 |
| N (Negotiable)  | 3 | 主指標固定（Brain4FMs 規定）；次要指標可選 |
| V (Valuable)    | 4 | 量化價值錨定（直接整合進 [[P118_Brain4FMs]] 2026 標準排行榜，符合 [[F25]] 規範） |
| E (Estimable)   | 3 | 評估管線已成熟；切分相容性風險低 |
| S (Small)       | 3 | 1 sprint 可完成（評估 + 比對 + JSON 輸出格式） |
| T (Testable)    | 5 | Gherkin 可寫；切分對應、指標計算皆可自動化測試 |

**結論**：S=3、E=3 → **不升級**，保留為 User Story。

---

## Story 8：GRL 對抗損失排程穩定化與監控告警

**身為**（As a）[[B04_LEM_system]] §7a 所述之語音 BCI 研究者，
**我想要**（I want to）有一個 GRL（Gradient Reversal Layer）權重 λ 之排程器（含預熱、上限、衝突偵測）與配套之 loss-curve 監控告警，
**以便於**（so that）緩解 [[P144_NeuroLM]] 既有的「gradient-reversal 對齊訓練不穩定」風險（step8 §Risk R1），避免 700 H100h 主結果運行因不穩定爆炸而報廢。

### 驗收條件（Acceptance Criteria）

**Scenario 1**：GRL 預熱排程正常運作
- **Given** 預訓練啟動，配置 `grl_schedule = linear_warmup(λ_max=1.0, warmup_steps=10000)`
- **When** 訓練至 step 5000
- **Then** 當前 λ 值在 0.4–0.6 之間（線性中段）
- **And** L_subj-adv 之 raw loss 仍有限（非 NaN/Inf）

**Scenario 2**：偵測到訓練爆炸時自動暫停
- **Given** 預訓練進行中，loss 監控啟動
- **When** 任一損失（L_mask / L_subj-adv / L_text-CL）於連續 ≥ 50 step 內梯度 norm > 100×（移動平均）或出現 NaN
- **Then** 系統發出告警事件 `loss_explosion_detected` 並暫停訓練（不浪費後續 H100h）
- **And** 自動保存最近一個合法 checkpoint 並建議排程器調整參數（降 λ 上限 / 增 warmup_steps）

#### INVEST 評分

| 維度 | 分數 (0-5) | 理由 |
|------|------------|------|
| I (Independent) | 3 | 排程器本身可獨立開發 + 模擬訓練測試；最終整合需 Story 2 |
| N (Negotiable)  | 4 | 排程策略可選：linear warmup / cosine / [[P144_NeuroLM]] 變體 |
| V (Valuable)    | 5 | 量化價值錨定（避免 700 H100h 主結果報廢，直接緩解 step8 §Risk R1） |
| E (Estimable)   | 2 | **[[P144_NeuroLM]] 既有不穩定先例、本身為「需要解決的未知」**：不易事先估準完成時間 → **觸發 Use Case 升級** |
| S (Small)       | 3 | 1–2 sprint 可完成 v1（排程器 + 監控）；不穩定排查可能拖長 |
| T (Testable)    | 4 | Gherkin 可寫；排程曲線、爆炸偵測、checkpoint 保存皆可單元/整合測試 |

**結論**：E=2 → 升級至 `step1_use_cases.md` UC-8。

---

## 自我掃描（Step 1）

**L1 錨定檢核**：
- Story 1–8 之「身為」槽位皆引用 [[B04_LEM_system]] §7a 或 [[F25_LEM_Evaluation_Benchmarking]] / [[P118_Brain4FMs]]，無「身為使用者」之 fabricated persona。
- Story 1–8 之「以便於」槽位皆引用至少一張 [[CARD_ID]]（[[F20]] / [[F22]] / [[F23]] / [[F24]] / [[F25]] / [[L04]] / [[P118]] / [[P144]] 等），且每條皆對應假說 H1 之具體量化目標或 step8 風險。
- 無「提升效率」之 generic 價值聲明。

**結論**：本次 Step 1 未產生 L1-missing 論述，已將備註追加至 `_unsupported_claims.md`。

---

→ 接續：**`step1_use_cases.md`** 含 UC-1（Story 1 升級）、UC-2（Story 2 升級）、UC-6（Story 6 升級）、UC-8（Story 8 升級）四個 Use Case 規格。
