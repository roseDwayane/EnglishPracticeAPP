# Step 1 — Use Cases（使用案例 / S 或 E ≤ 2 升級規格）

> **上游來源**：`step1_user_stories.md`
> **觸發規則**：INVEST 評分中 **S ≤ 2** 或 **E ≤ 2** 之 Story 自動升級至 Use Case
> **日期**：2026-05-24
> **產出語言**：繁體中文（Rule 6）

本檔案規範 4 個自 Story 升級而來之 Use Case：

| UC | 對應 Story | 升級原因 |
|----|------------|---------|
| UC-1 | Story 1 — 統一 6 語料為 SAPL-EEG 預訓練張量集 | S=2 |
| UC-2 | Story 2 — 三目標聯合預訓練 SAPL-EEG ~150M 骨幹 | S=1, E=2 |
| UC-6 | Story 6 — 三目標 vs 留一目標消融證據產出 | S=2 |
| UC-8 | Story 8 — GRL 對抗損失排程穩定化與監控告警 | E=2 |

---

## Use Case UC-1：統一 6 語料為 SAPL-EEG 預訓練張量集

> **觸發原因**：Story 1 之 INVEST 評分 S=2，超過閾值（≤2）。
> **對應 User Story**：見 `step1_user_stories.md` §Story 1。

### 範圍（Scope）

**IN**：6 個 EEG 語料（含 [[P152_TUEG]] 及 Chisco / 3M-CPSEED / Thinking-Out-Loud / ChineseEEG / KARA-ONE 等候選）之下載、resample 至 256 Hz、64-channel 對齊、phoneme-onset annotation、subject-level split、`split_manifest.json` 輸出。
**OUT**：模型骨幹、訓練流程、評估指標、語料 IRB 申請（假設既有授權，見前置條件）。錨定至 [[F20_LEM_Pretraining_Data_Engineering]]。

### 主要使用者（Primary Actor）

[[B04_LEM_system]] §7a 所述之非侵入式語音 BCI 研究者（負責 SAPL-EEG 預訓練之主團隊）。

### 利害關係人 / 利益（Stakeholders & Interests）

- **語音 BCI 研究者（主團隊）**：在乎張量集規模 ≥ 1.5M 樣本、subject-level split 正確、phoneme-onset coverage ≥ 90%
- **[[P118_Brain4FMs]] 基準維護者**：在乎切分檔與其 2026 標準相容（供 Story 7 使用）
- **資料來源原作者**：在乎本研究尊重語料 license 與引用規範

### 前置條件（Preconditions）

- 6 個語料之 IRB 授權與下載連結已備齊（[[F20_LEM_Pretraining_Data_Engineering]]）
- ≥ 50 TB 儲存空間 + 高速 NAS 可寫
- Whisper-Forced-Aligner 多語言對齊管線已建置（含 Chinese / English / 多語）
- raw 語料 metadata（sampling rate、channel layout、subject_id 標籤）可由原始檔案解析

### 觸發條件（Trigger）

研究者於 Sprint 1 第一天執行 `unify_corpora --config configs/sapl_main.yaml`。

### 主要流程（Main Success Flow）

1. 研究者啟動 `unify_corpora` 流水線並指定 6 語料來源 + 輸出路徑
2. 系統並行下載 6 個語料 raw 檔（rate-limited per source；hash-based dedup cache）
3. 系統解析各語料原生 sampling rate / channel layout / subject_id 並輸出 `metadata.json`
4. 系統 resample 全部訊號至 256 Hz；經 64 ch ICA + 空間插值統一至 64 channel layout
5. 系統呼叫 Whisper-Forced-Aligner 對含語音之語料產出 phoneme-onset annotation
6. 系統執行 subject-level split：依 `subject_id` 切 train/val/test 並輸出 `split_manifest.json`
7. 系統將張量集寫入 HDF5/WebDataset 並計算 SHA256
8. 系統執行**leakage 防護單元測試**：斷言三段切分之 `subject_id` 集合兩兩交集為空
9. **後置狀態**：張量集 + manifest + metadata 三檔已就緒，可供 Story 2 預訓練流水線使用

### 替代流程（Alternative Flows）

- **AF-1（某語料缺音素級標註）**：於步驟 5 時若某語料無語音音軌（如純想像語音 EEG），跳過 phoneme-onset 對齊，於 manifest 標記 `phoneme_annotation = "absent"`；此語料樣本只供 L_mask、L_subj-adv 損失使用，不參與 L_text-CL 對比學習。
- **AF-2（通道數異於 16/23/64/128）**：於步驟 4 時若某語料通道數為非標準值（如 19 ch），優先採空間插值補齊至 64 ch；插值置信度寫入 metadata。

### 例外流程（Exception Flows）

- **EF-1 — 某語料下載失敗 / 鏡像不可用**
  - 偵測時機：步驟 2 之單一 source 連續 3 次重試失敗
  - 處理：嘗試 backup mirror；若仍失敗則記錄 `corpus_unavailable` 並跳過該語料；繼續其餘語料
  - 對 Actor 之可見影響：最終 manifest 含 `partial_corpus = true` 且樣本數可能 < 1.5M（觸發 CP 警示）
- **EF-2 — phoneme-onset 對齊 confidence < 0.7**
  - 偵測時機：步驟 5 對每個 segment 計算 confidence 後
  - 處理：將該 segment 標記為 `low_align_conf = true`，**保留於張量集**（不丟棄），預訓練時以低權重採樣
  - 對 Actor 之可見影響：manifest 含 `low_align_conf_ratio` 統計；> 30% 時觸發人工檢視
- **EF-3 — subject-level split 後某 class 在 val/test 比例失衡（< 5%）**
  - 偵測時機：步驟 6 切分後
  - 處理：採 stratified sampling 重切；若仍失衡則於 manifest 標記 `class_imbalance_warning`
  - 對 Actor 之可見影響：警示於終端輸出，繼續但建議人工檢視

### 成功後置條件（Postconditions on Success）

- 張量集檔案存在於 `data/sapl_eeg_pretrain_v1.h5`（或 webdataset shards）
- `metadata.json` 含 corpus list、sampling rate、channel count、sample count、SHA256
- `split_manifest.json` 含 train/val/test 三段 subject_id 列表
- leakage 單元測試通過（CI artifact 留證）

### 失敗後置條件（Postconditions on Failure）

- 若 EF-1 觸發且最終樣本數 < 1M：張量集**不發佈為 v1**，需 CP gate 決定是否補語料或降規模
- 若 EF-3 觸發未解：張量集仍輸出但標記 `experimental = true`，下游 Story 不可使用作為主結果

### 開放問題 / 已知未知（Open Questions）

- ❓ 6 語料中究竟哪 6 個入選？需與假說 H1 step8 §IN-scope 對齊（待 CP 確認）
  - 需要哪份資訊才能解開：step8_hypothesis_specification.md §IN-scope corpora 列表
- ❓ Chinese / English / 多語對齊器是否需 fine-tune Whisper？
  - 需要哪份資訊：先跑 1 語料試片，觀察 confidence 分布

### 預估拆解（Estimated Decomposition into smaller Stories）

> 因為 S=2，列出此 Use Case 應拆成之子 Story（供 Step 6 `implement-agile` 排程使用）。

- **Story 1.1** — 6 語料下載 + 儲存佈建 + dedup cache（預估 S ≈ 4，1 sprint）
- **Story 1.2** — Resample + 64 ch 對齊工具庫（預估 S ≈ 3，1 sprint）
- **Story 1.3** — Whisper-Forced-Aligner phoneme-onset 管線（預估 S ≈ 2，可能再拆）
- **Story 1.4** — Subject-level split + leakage 防護單元測試（預估 S ≈ 4，0.5 sprint）

---

## Use Case UC-2：三目標聯合預訓練 SAPL-EEG ~150M 骨幹

> **觸發原因**：Story 2 之 INVEST 評分 S=1 / E=2，雙超閾值（≤2）。
> **對應 User Story**：見 `step1_user_stories.md` §Story 2。

### 範圍（Scope）

**IN**：~150M 參數 Spatio-Temporal Transformer 骨幹（criss-cross attention from [[P123_CBraMod]]、rotary embeddings、channel-as-sentence tokenization from [[P124_Channel-as-Sentence_Tokenization]]）之三目標（L_mask + L_subj-adv + L_text-CL）聯合預訓練；4×H100 節點主結果運行 700 H100h；checkpoint 寫出。
**OUT**：通道 adapter 內部設計（Story 3）、GRL 排程器（Story 8）、下游 fine-tune（Story 4/5）。

### 主要使用者（Primary Actor）

[[B04_LEM_system]] §7a 之語音 BCI 研究者（含其工程協作者，負責 H100 cluster 操作）。

### 利害關係人 / 利益（Stakeholders & Interests）

- **語音 BCI 研究者**：在乎收斂、最終 BLEU-1 達 ≥ 4 pp 增益目標
- **H100 cluster 管理者**：在乎 700 H100h 預算不超支、不因不穩定而報廢
- **論文 reviewer**：在乎三損失組合確實是新型聯合（區別於 [[P144_NeuroLM]] / [[P135_LaBraM]] 等基準）

### 前置條件（Preconditions）

- UC-1（Story 1）之張量集已就緒且通過 leakage 測試
- Story 3 之通道 adapter 已 v1 完成且通過單元測試
- UC-8（Story 8）之 GRL 排程器已 v1 完成且通過模擬訓練測試
- 4×H100 節點已預約且 distributed training framework（如 DeepSpeed / FSDP）已配置
- 凍結之多語言文本編碼器已下載且 embedding cache 已建置

### 觸發條件（Trigger）

研究者於 Sprint 5（資料工程完成後）執行 `pretrain_sapl_eeg --objective all3 --budget 700h --config configs/sapl_main.yaml`。

### 主要流程（Main Success Flow）

1. 研究者於 H100 cluster 啟動 `pretrain_sapl_eeg` job
2. 系統載入張量集 + adapter + 骨幹 + 三損失模組 + GRL 排程器
3. 系統執行 warmup（前 N step）以穩定三損失尺度
4. 系統進入主訓練迴圈：每 step 計算 L_mask + λ·L_subj-adv（含 GRL）+ μ·L_text-CL
5. 系統每 K step 寫 checkpoint 與 loss-curve 至 W&B / TensorBoard
6. 系統觸發 UC-8 之爆炸偵測器（背景監控）
7. 訓練於 ≤ 700 H100h 內完成 ≥ 1 epoch
8. **後置狀態**：`checkpoints/sapl_eeg_main/` 含最終 weights + tokenizer + config + 訓練曲線

### 替代流程（Alternative Flows）

- **AF-1（部分 H100 節點掉線）**：於步驟 4 時若 4 節點中有 1 掉線，採 elastic training 自動 reshard 至 3 節點繼續；訓練時間延長但不中止；於最終 metadata 標記 `node_drops` 事件。
- **AF-2（記憶體不足）**：於步驟 4 若 OOM，自動降 batch size 並增 gradient accumulation；於 metadata 標記實際 effective batch size。

### 例外流程（Exception Flows）

- **EF-1 — GRL 對抗損失發散（[[P144_NeuroLM]] 風險 R1）**
  - 偵測時機：UC-8 監控器偵測 L_subj-adv 之 raw loss > 移動平均 100× 連續 50 step
  - 處理：暫停訓練；UC-8 排程器自動降 λ 上限或增 warmup_steps；研究者人工確認後續訓
  - 對 Actor 之可見影響：訓練暫停告警；W&B 留訊；可能損失若干 H100h
- **EF-2 — 三損失梯度衝突**
  - 偵測時機：監控器偵測任兩損失梯度餘弦相似度 < -0.5 連續 ≥ 100 step
  - 處理：自動觸發 PCGrad / GradVac 等多任務梯度修正；於 metadata 標記
  - 對 Actor 之可見影響：訓練繼續；最終結果中標記是否啟用梯度修正
- **EF-3 — checkpoint 寫入失敗（磁碟滿 / 權限）**
  - 偵測時機：步驟 5 寫入時 IO 錯誤
  - 處理：重試 3 次；仍失敗則寫入備援路徑並告警
  - 對 Actor 之可見影響：最近一份 checkpoint 仍保存；訓練不中斷

### 成功後置條件（Postconditions on Success）

- `checkpoints/sapl_eeg_main/{weights, tokenizer, config, train_log}` 完整存在
- W&B / TensorBoard run 含完整三損失曲線
- `training_summary.json` 含實際使用 H100h、epoch 數、最終 loss 值

### 失敗後置條件（Postconditions on Failure）

- 若 700 H100h 用罄但未達 1 epoch：保留最近 checkpoint 並進入 CP gate 決議（再申請預算 / 降規模重啟 / 降目標）
- 若連續 ≥ 3 次 EF-1 觸發：訓練視為配方失敗，需回 step8 §Risk R1 與 [[P144_NeuroLM]] 重新檢視 GRL 設計

### 開放問題 / 已知未知（Open Questions）

- ❓ 三損失權重 λ、μ 之最佳值未知（無 hyperparameter sweep 預算 R3）
  - 需要哪份資訊：[[P135_LaBraM]] + CLIP informed defaults + 主團隊先驗
- ❓ L_text-CL 之 negative sampling 策略（in-batch vs hard negatives）未定
  - 需要哪份資訊：先跑 small-scale ablation（10K 樣本）比對
- ❓ criss-cross attention 與 channel-as-sentence tokenization 之組合於 150M 規模是否 stable
  - 需要哪份資訊：小規模骨幹（~30M）煙霧測試

### 預估拆解（Estimated Decomposition into smaller Stories）

> 因為 S=1、E=2，此 Use Case 必須拆為多 sprint 子工作：

- **Story 2.1** — 骨幹 + 三損失模組整合 + 小規模煙霧測試（~30M params, 10K samples）（S ≈ 3，1 sprint）
- **Story 2.2** — 4×H100 distributed training pipeline 配置 + checkpoint IO（S ≈ 3，1 sprint）
- **Story 2.3** — 主結果 700 H100h 運行（S ≈ 2，跨 4 sprint）
- **Story 2.4** — 訓練後 sanity check（loss 曲線、checkpoint 完整性、收斂指標）（S ≈ 4，0.5 sprint）

---

## Use Case UC-6：三目標 vs 留一目標消融證據產出

> **觸發原因**：Story 6 之 INVEST 評分 S=2，超過閾值（≤2）。
> **對應 User Story**：見 `step1_user_stories.md` §Story 6。

### 範圍（Scope）

**IN**：三組「留一目標」消融運行（移除 L_mask、移除 L_subj-adv、移除 L_text-CL）+ 對照表產出（BLEU-1、跨受試者標準化準確率、Cohen's κ）+ 95% bootstrap CI（n=1000）。
**OUT**：超參數 sweep、骨幹架構消融（屬另一假說）、可解釋性分析（屬延伸）。

### 主要使用者（Primary Actor）

[[B04_LEM_system]] §7a 之語音 BCI 研究者。

### 利害關係人 / 利益（Stakeholders & Interests）

- **語音 BCI 研究者**：在乎能否回答 [[F22_LEM_Pretraining_Objective]] 之未答問題（三目標個別貢獻）
- **論文 reviewer**：在乎消融證據是否完整支撐「三目標互補」之主張
- **H100 cluster 管理者**：在乎 3 組消融之預算配置不擠壓主結果

### 前置條件（Preconditions）

- UC-2（Story 2）主結果已穩定產出且 BLEU-1 達 ≥ 4 pp 增益目標
- 預訓練預算剩餘 ≥ 700 H100h（可拆 3×230h 或 1×700h+ 子集策略）
- 評估管線（Story 5）已就緒，可即時評估各消融 checkpoint
- 統計工具庫（bootstrap CI、paired test）已建置

### 觸發條件（Trigger）

研究者於 Sprint 14（主結果完成後）執行 `ablation --leave-one-out {mask, subj-adv, text-cl} --budget 700h`。

### 主要流程（Main Success Flow）

1. 研究者啟動消融排程器並選擇策略（A：3×~230h 完整重訓 / B：1×700h+ 低樣本子集多運行）
2. 系統依策略啟動 3 個 leave-one-out 預訓練 run（共用 UC-1 之張量集與 Story 3 之 adapter）
3. 每個 run 完成後系統呼叫 Story 5 評估管線
4. 系統蒐集 4 列（full / no-mask / no-adv / no-cl）× 多指標之結果
5. 系統計算 95% bootstrap CI（n=1000）並產出 `ablation_table.csv` + `ablation_plot.png`
6. **後置狀態**：對照表與圖可直接嵌入論文 §Ablation 章節

### 替代流程（Alternative Flows）

- **AF-1（H100 預算不足）**：於步驟 1 採策略 B（低樣本子集，30% 樣本量 + ~80 H100h/run），於對照表標記 `ablation_subset = 0.3` 並於論文 Discussion 註明此 limitation。
- **AF-2（某 leave-one-out run 不收斂）**：將該行標記 `did_not_converge = true` 並列出 raw loss 終值；不視為「該目標可移除」，而視為「需後續穩定化研究」。

### 例外流程（Exception Flows）

- **EF-1 — leave-one-out 結果與假說相反（移除 L_subj-adv 並未顯著降跨受試者 BLEU-1）**
  - 偵測時機：步驟 4 結果蒐集後
  - 處理：**不修改結果**；於 Discussion 章節據實討論並修正主張；可能需補做 subject-conditional pretrain ablation 釐清
  - 對 Actor 之可見影響：論文主張需調整；不視為 bug
- **EF-2 — 統計檢定發現 CI 重疊大（無顯著差異）**
  - 偵測時機：步驟 5 CI 計算後
  - 處理：報告觀察值與 CI；不誇大效應；考慮再加 seed 重複以縮 CI
  - 對 Actor 之可見影響：論文主張採保守措辭

### 成功後置條件（Postconditions on Success）

- `ablation_table.csv` 含 4 列 × 多指標 + CI
- `ablation_plot.png` 含視覺化（bar chart + error bar）
- 3 組消融 checkpoint 留存（供延伸研究用）

### 失敗後置條件（Postconditions on Failure）

- 若 AF-1 + EF-2 同時觸發：消融視為 inconclusive，於論文中明確標示為 limitation 並建議未來工作

### 開放問題 / 已知未知（Open Questions）

- ❓ 採策略 A（完整重訓）還是 B（低樣本子集）？
  - 需要哪份資訊：H100 cluster 預算實際剩餘 + 論文 reviewer 對 ablation 嚴謹度之期待
- ❓ 是否額外做「leave-two-out」（同時移除兩目標）？
  - 需要哪份資訊：主團隊與顧問討論論文敘事是否需要

### 預估拆解（Estimated Decomposition into smaller Stories）

- **Story 6.1** — 消融排程器 + 策略 A/B 選擇邏輯（S ≈ 4，0.5 sprint）
- **Story 6.2** — 3 組 leave-one-out 預訓練運行（S ≈ 2，跨 2–3 sprint）
- **Story 6.3** — 對照表 + CI + 視覺化（S ≈ 4，0.5 sprint）

---

## Use Case UC-8：GRL 對抗損失排程穩定化與監控告警

> **觸發原因**：Story 8 之 INVEST 評分 E=2，超過閾值（≤2）。
> **對應 User Story**：見 `step1_user_stories.md` §Story 8。

### 範圍（Scope）

**IN**：GRL 權重 λ 排程器（含 linear warmup、cosine 等可選曲線、衝突偵測、自動調參）+ loss-curve 監控告警（爆炸偵測、自動暫停、checkpoint 保存）。
**OUT**：對抗損失本身的設計（屬 Story 2 / UC-2 範圍）、下游評估（Story 5）。

### 主要使用者（Primary Actor）

[[B04_LEM_system]] §7a 之語音 BCI 研究者（含 ML infra 工程協作者）。

### 利害關係人 / 利益（Stakeholders & Interests）

- **語音 BCI 研究者**：在乎主結果運行不報廢、不浪費 700 H100h
- **H100 cluster 管理者**：在乎 SLA 與預算
- **後續延伸研究團隊**：在乎排程器可重複用於其他對抗設計實驗

### 前置條件（Preconditions）

- W&B / TensorBoard log 基礎設施已配置
- 通知通道（Slack / Email webhook）已建置
- 模擬訓練環境（小規模骨幹 + 假資料）已就緒可供排程器壓測

### 觸發條件（Trigger）

研究者於 Sprint 4（資料工程接近完成）開始開發；於 Sprint 5 起整合進 UC-2 之主結果運行。

### 主要流程（Main Success Flow）

1. 研究者配置排程策略（如 `linear_warmup(λ_max=1.0, warmup_steps=10000)`）並啟動排程器
2. 排程器於每 step 依當前 step 計算 λ 值並寫入 GRL 模組
3. 監控器訂閱訓練 loss 流並計算移動平均、梯度 norm、餘弦相似度
4. 監控器於異常條件達成時觸發告警事件
5. 告警處理器執行自動行動（暫停訓練 / 自動降 λ / 保存 checkpoint / 通知人類）
6. **後置狀態**：訓練穩定推進，或於異常時優雅停止並保留可恢復狀態

### 替代流程（Alternative Flows）

- **AF-1（人工覆寫 λ）**：研究者透過 CLI 工具直接調整 λ；排程器接收覆寫信號並於下個 step 應用；記錄 `manual_override` 事件於 W&B。
- **AF-2（cosine 排程切換）**：研究者於主結果運行中段切換為 cosine 退火；排程器於 checkpoint 邊界執行平滑切換。

### 例外流程（Exception Flows）

- **EF-1 — 監控器自身故障（W&B 斷線）**
  - 偵測時機：監控器發送心跳失敗
  - 處理：切換至本地 log fallback；訓練不中斷
  - 對 Actor 之可見影響：告警通道延遲；最近事件存於本地檔
- **EF-2 — 排程器自身爆 NaN（λ 計算錯誤）**
  - 偵測時機：每 step 排程器自檢
  - 處理：fallback 至 λ = 0（暫時停 GRL）並告警人類
  - 對 Actor 之可見影響：訓練退化為「無對抗損失」狀態；研究者需立即介入
- **EF-3 — 告警 false-positive（誤判爆炸）**
  - 偵測時機：訓練暫停後人工檢視 loss 曲線
  - 處理：研究者覆寫告警；排程器累計 false-positive 計數；超過閾值（如 3 次）則自動放寬偵測閾值
  - 對 Actor 之可見影響：浪費若干 H100h 但建立信賴機制

### 成功後置條件（Postconditions on Success）

- 排程器與監控器作為獨立模組（可被 UC-2 與未來其他 run 重用）
- 文件含排程策略、異常處理 SOP、人工覆寫指南
- 模擬訓練環境之單元 + 整合測試通過

### 失敗後置條件（Postconditions on Failure）

- 若 EF-2 連續 ≥ 2 次：排程器降級為純 linear（最簡），不再嘗試複雜策略；於 UC-2 中採保守 λ
- 若 EF-3 之 false-positive 超 5 次：人工檢視告警邏輯本身，可能整體重構

### 開放問題 / 已知未知（Open Questions）

- ❓ λ_max 應為多少？[[P144_NeuroLM]] 用 1.0，但於 150M 規模 + 多語料聯集未驗證
  - 需要哪份資訊：小規模煙霧測試（同 UC-2 Story 2.1）之 sweep
- ❓ 偵測閾值（梯度 norm > 100× 移動平均、餘弦 < -0.5）是否過嚴 / 過鬆？
  - 需要哪份資訊：跑 1 次「健康」訓練蒐集 baseline 分布
- ❓ 是否需自適應排程（依當前 loss 動態調 λ）而非固定排程？
  - 需要哪份資訊：固定排程的失敗率是否高於可接受門檻

### 預估拆解（Estimated Decomposition into smaller Stories）

> 因為 E=2（高度不確定）：

- **Story 8.1** — GRL 排程器 + 多策略支援（linear / cosine / manual）+ 單元測試（S ≈ 4，1 sprint）
- **Story 8.2** — Loss-curve 監控器 + 告警事件 schema + 通知整合（S ≈ 4，1 sprint）
- **Story 8.3** — 整合進 UC-2 + 模擬壓測 + 健康 baseline 蒐集（S ≈ 3，0.5 sprint）
- **Story 8.4** — False-positive 校正機制（依實際運行回饋）（S ≈ 4，跨多 sprint，背景進行）

---

## 升級總結

| UC | S | E | 拆解後子 Story 數 | 預估總 sprint |
|----|---|---|--------------------|---------------|
| UC-1 | 2 | 3 | 4 | ~3 sprints |
| UC-2 | 1 | 2 | 4 | ~6 sprints |
| UC-6 | 2 | 3 | 3 | ~3 sprints |
| UC-8 | 3 | 2 | 4 | ~3 sprints |

**合計拆解後子 Story 數**：15
**含原 4 個未升級 Story（Story 3 / 4 / 5 / 7）合計**：19 個可排程之 Story 候選，供 Step 6 `implement-agile` 使用。
