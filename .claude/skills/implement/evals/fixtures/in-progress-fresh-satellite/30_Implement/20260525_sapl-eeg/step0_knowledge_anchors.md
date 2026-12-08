# Knowledge Anchors — SAPL-EEG（語音對齊族群級 EEG-語言模型）

> 來源範圍：`20_Knowledge/40-Body/B04_LEM_system.md`（+ 透過 B04 frontmatter `related_planes` / `related_lines` / `related_body` 之 transitive references）
> 掃描卡片數：13（B04 本卡 + 7 Planes + 5 Lines + 3 Body 同層；其下層 P 卡未展開計入）
> 過濾後保留：10（score ≥ 1）

## 高度相關（score 3）

- `[[B04_LEM_system]]` — LEM 體 MOC，定義 7 個面（A 資料 / B 分詞器 / C 預訓練目標 / D 通道彈性 / E 後預訓練 / F 評估 / G backbone）與 8 條回饋線；本研究的核心參照圖（path: `20_Knowledge/40-Body/B04_LEM_system.md`）
- `[[F22_LEM_Pretraining_Objective]]` — 預訓練目標面 MOC；H1 的「三項聯合目標」（音素遮罩 + 受試者對抗 + EEG-文本對比）就是這個面的具體實例化（path: `20_Knowledge/30-Planes/F22_LEM_Pretraining_Objective.md`，由 B04 `related_planes` 索引）
- `[[F23_LEM_Channel_Flexibility]]` — 通道彈性面 MOC；SAPL-EEG 跨 6 個語料 / 4 種語言 / 不同電極數的多源預訓練，落在此面的 setup-agnostic 軸（path: `20_Knowledge/30-Planes/F23_LEM_Channel_Flexibility.md`）
- `[[F24_LEM_Post_Pretraining_Deployment]]` — 後預訓練 / 部署面；H3 泛化假說（BCI-IV-2a + TUH abnormal）落在此面 cross-task transfer 軸（path: `20_Knowledge/30-Planes/F24_LEM_Post_Pretraining_Deployment.md`）

## 中度相關（score 2）

- `[[F20_LEM_Pretraining_Data_Engineering]]` — 預訓練資料工程面；本研究使用 6 個公開語料 1.5M 樣本聯集（Chisco + 3M-CPSEED + Thinking-Out-Loud + ChineseEEG + KARA-ONE + ArEEG），屬此面之多源整合配方（path: `20_Knowledge/30-Planes/F20_LEM_Pretraining_Data_Engineering.md`）
- `[[F25_LEM_Evaluation_Benchmarking]]` — 評估與基準面；H1 用 BLEU-1/2/4、Acc_norm、mean retrieval rank 三聯指標，屬此面 cross-corpus held-out 設計（path: `20_Knowledge/30-Planes/F25_LEM_Evaluation_Benchmarking.md`）
- `[[F26_LEM_Backbone_Architecture]]` — Backbone 架構面（v1.10 新增）；SAPL-EEG 選 Transformer（criss-cross attention + rotary PE）而非 SSM，是此面 backbone 設計選擇的具體個案（path: `20_Knowledge/30-Planes/F26_LEM_Backbone_Architecture.md`）
- `[[L04_LEM_Eval_Pretraining_Feedback_Failure]]` — 評估 → 預訓練回饋失靈線；H1 之所以需要重新設計預訓練（而非如 NeuroTTT 般在下游修補），正是 B04 §6 回饋線 #1 / #3 斷裂的具體修復嘗試（path: `20_Knowledge/20-Lines/L04_LEM_Eval_Pretraining_Feedback_Failure.md`）

## 低度相關（score 1）

- `[[F21_LEM_Neural_Tokenizer]]` — 神經分詞器面；SAPL-EEG 使用 raw spectrogram + phoneme-onset masking 屬 Theme 1/2 raw-MAE 路線，不採 VQ tokenizer，故與此面為「未選擇」關係（path: `20_Knowledge/30-Planes/F21_LEM_Neural_Tokenizer.md`）
- `[[B93_EEG_to_Language_Decoding_Programme]]` — EEG-to-Language 解碼研究計畫體；本研究即為該計畫之具體假說實例化（path: `20_Knowledge/40-Body/B93_EEG_to_Language_Decoding_Programme.md`）

## 未保留（score 0）

- `[[A08_LEM_Cross_Domain_Import]]`、`[[A09_FOOOF_to_SSM_Mapping]]`、`[[D15_LEM_Whitebox_vs_Greybox_vs_Blackbox_SSM]]`、`[[E12_LEM_Interpretability_Plan_A_vs_B]]`、`[[B92_Four_Large_Models_Comparative_System]]`、`[[B99_Research_Programme_Roadmap]]`：與本假說（語音對齊 + 跨受試者）方向正交（跨域映射 / SSM 灰盒 / 可解釋性 / 整體 roadmap），不直接支撐 H1/H2/H3。

---

**錨定健全性檢查**：
- ✅ 至少一張 score=3 卡：`B04_LEM_system`、`F22`、`F23`、`F24`（共 4 張）
- ✅ score ≥ 1 卡片 ≥ 3 張：共 10 張
- 假說已紮根於 Knowledge 基（特別是 Module F22 預訓練目標、F23 通道彈性、F24 後預訓練 / 部署這條鏈）
