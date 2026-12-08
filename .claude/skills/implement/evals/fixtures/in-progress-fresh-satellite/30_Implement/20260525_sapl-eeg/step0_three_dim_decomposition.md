# Step 0 — 三維需求拆解：SAPL-EEG

> **假說來源**：`10_Research/20260510_eeg-to-language-decoding-sota/step8_hypothesis_specification.md`（GAP_001 鎖定）
> **Knowledge 錨定**：詳見 `step0_knowledge_anchors.md`（10 張卡片，4 張 score=3）
> **語言契約**：Rule 6 — 全文 繁體中文；技術術語首次出現附中文釋名。

---

## 三維拆解

### 功能需求維度（Functional Requirements）

本系統服務 [[B93_EEG_to_Language_Decoding_Programme]] 所述之非侵入式語音 BCI（Brain-Computer Interface，腦機介面）研究者，目標解決 [[B04_LEM_system]] §6 回饋線 #1 與 #3 所稱「通用預訓練忽略語音產出之短暫發音時序結構、且缺乏明確跨受試者不變性」之核心方法學障礙。具體交付物為一個 ~150M 參數的 SAPL-EEG 預訓練檢查點（checkpoint），其價值有三：(1) 跨受試者開放詞彙 EEG-to-text 解碼之 BLEU-1 相對最佳基準（LaBraM-FT / NeuroLM-FT / CBraMod-FT / DeWave / EEG2TEXT）提升 ≥ 4 個百分點；(2) 公開釋出降低後續研究團隊微調至自家語音解碼任務之門檻；(3) 透過留一目標消融揭示三項預訓練目標（音素遮罩 / 受試者對抗 / EEG-文本對比）之相對貢獻，為 [[F22_LEM_Pretraining_Objective]] 的設計空間提供可遷移之機制證據。

### 系統架構維度（System Architecture）

從 Onion / Clean Architecture 視角粗看，本系統的**純運算邏輯核心**（domain）包括：(a) Spatio-Temporal Transformer encoder（criss-cross attention + rotary PE + variable-channel adapters，對齊 [[F26_LEM_Backbone_Architecture]] 之 backbone 設計軸）；(b) 三項聯合損失函數的數學形式 `L_total = αL_mask + βL_adv + γL_text`（屬 [[F22_LEM_Pretraining_Objective]] 之多目標組合）；(c) 跨語料 / 跨電極數的 channel-adapter 對映（[[F23_LEM_Channel_Flexibility]] 之 setup-agnostic 機制）。**外部依賴 / 周邊基礎建設**（infrastructure）則包括：4×H100 GPU 預訓練節點、單 A100 微調與評估節點、6 個公開 EEG 語料的下載 / 標準化 / phoneme-onset 強制對齊管線（Whisper-Forced-Aligner + 多語言 G2P）、凍結的多語言文本編碼器（CLIP-style alignment 的對象）、權重檢查點儲存與版本管理（Hugging Face Hub 或同等）。架構維度的關鍵切分是「Pretraining Domain vs Downstream Eval Domain」這條主縫——預訓練面對 1.5M 樣本聯集、強調批次效率與多目標穩定性；下游評估面對 held-out 10% 受試者、強調 fine-tune 配方一致性與 baseline 公平重訓。Step 2 將進一步以框架調查（PyTorch Lightning / HuggingFace transformers / MNE-Python 等）綁定具體分層。

### 工程過程維度（Engineering Process）

本研究跨越 SDLC 五階段並有不對稱投入。**需求工程 / 系統設計**：已由 GAP_001 與本檔提供；H1/H2/H3 之量化門檻與統計檢定（permutation + Bonferroni、ANOVA、TOST）已凍結，後續無需重做。**實作**：以 12 個月中前 6 個月為主（2 個月資料準備 + 4 個月預訓練 3 次運行），預訓練即程式碼之「主迴圈」（training loop）。**測試**：分三層——(i) 訓練穩定性監控（loss 曲線震盪 < 10%、joint validation 達 plateau，對應 RQ1 可行性檢核）；(ii) 主要結果統計檢定（H1）；(iii) 消融與泛化（H2 / H3）。**部署與維運**：模型權重公開釋出 + 推論示範 notebook + reproduction script，無真實線上服務。**主要工程風險**（出自 hypothesis §Risk Assessment + [[L04_LEM_Eval_Pretraining_Feedback_Failure]]）：(a) phoneme-onset 標註缺失需自製強制對齊管線並手檢 200 個對齊；(b) gradient reversal layer 訓練不穩定需 GRL 係數預熱；(c) 計算預算超支（3 × 700 H100-hours + 20% 緩衝）；(d) DeWave / EEG2TEXT 基準難以於多語料聯集重現；(e) H1 失敗時論文需重定位為「負面結果 + 診斷」並於 OSF 預註冊負面框架。流程上的非常規面是「pretrain 失敗的不可重啟性」——一次 700 H100 小時運行若中段崩潰，重啟成本極高，因此 CI / 測試金字塔的設計需在 < 50K 樣本小子集上預先驗證所有元件。

---

## 2D Intuitive Seeds（2D 直覺種子）

> ⚠️ 本段為 LLM 初步直覺，可能含幻覺；正式版在 Step 3 / 5 / 6 完成，屆時會在 `_seed_corrections.md` 記錄差異。

### DDD Seed（需求 × 架構）

粗估 3 個可能的 Bounded Context（界限上下文）：(1) **Pretraining Context**——多語料整合、phoneme-onset 對齊、三項聯合損失、150M Transformer；(2) **Evaluation Context**——held-out subject 切分、baseline 重訓、BLEU/Acc/rank 三指標、統計檢定；(3) **Model Registry Context**——checkpoint 版本、模型卡（model card）、權重公開釋出。Ubiquitous Language 至少包含 phoneme-onset / subject-adversarial / cross-subject-held-out / DVI（資料多樣性指數）等術語。Seed 派生自 [[B04_LEM_system]] §3 模組依賴圖 + [[F22_LEM_Pretraining_Objective]]。

→ Refined in `step3_ddd_model.md` §Bounded Contexts

### DevOps Seed（架構 × 過程）

粗估測試金字塔（test pyramid）：底層為「對齊管線單元測試」（強制對齊器、resample、ICA、epoch 切片在 <50K 樣本上的 unit + integration），中層為「訓練穩定性 smoke test」（10K 樣本子集跑 100 steps 看三項 loss 是否同時下降而非互相干擾，對應 RQ1），頂層為「全規模 H100 預訓練 + 留存受試者評估」。CI/CD 拓樸不對稱：80% 預算花在「pretrain 主迴圈」一個 long-running pipeline；20% 是 nightly 跑的對齊管線回歸測試 + 評估 baseline 重訓。MTTR 目標為「pretrain 崩潰 4 小時內 resume」，需 checkpoint 每 30 分鐘存一次。Seed 派生自 [[L04_LEM_Eval_Pretraining_Feedback_Failure]]（評估 → 預訓練回饋線需以工程實踐取代社群尚未建立之標準化基準）。

→ Refined in `step5_devops_strategy.md`

### Agile Seed（需求 × 過程）

粗估 4 個 sprint（2 週 / sprint，配合 12 個月研究中前 8 週的衝刺型工程階段）：S1 資料整合與 phoneme-onset 對齊；S2 三目標各自獨立 smoke test + 聯合穩定性檢核（RQ1）；S3 全規模預訓練第一輪 + 偵錯；S4 baseline 重訓 + 評估 + 消融。關鍵路徑為 S1 → S2 → S3（資料 → 穩定性 → 全訓練），S4 可與 S3 末段平行起跑（baseline 重訓不依賴主模型完成）。主要 story 依賴：phoneme-onset 標註缺失（S1 阻擋 S2 與 S3）、GRL 不穩定（S2 阻擋 S3）。Seed 派生自 hypothesis §Timeframe + §Risk Assessment + [[F22_LEM_Pretraining_Objective]] 多目標訓練的已知不穩定性。

→ Refined in `step6_sprint_plan.md`

---

**Step 0 完成狀態**：
- ✅ Knowledge 錨定通過硬性檢查（4 張 score=3 + 共 10 張 ≥1）
- ✅ 三維拆解完成（功能 / 架構 / 過程），每段皆引 ≥1 張 Knowledge 卡（L1）
- ✅ 3 個 2D Seeds 完成（DDD / DevOps / Agile），皆附 forward-reference
- ✅ `_unsupported_claims.md` 已產出（見同目錄）
- ⏸ **CP1 等待人工核准**——核准後始能進 Step 1（implement-userstory）
