# Step 0 — 三維需求拆解（SAPL-EEG）

> **來源假說**：`10_Research/20260510_eeg-to-language-decoding-sota/step8_hypothesis_specification.md`
> **鎖定 Knowledge 範圍**：`20_Knowledge/40-Body/B04_LEM_system.md` + 透過 `[[ ]]` 遞移引用之 34 張卡片（共 35 張保留卡片，詳見 `step0_knowledge_anchors.md`）
> **日期**：2026-05-24
> **核心命題**：以「音素起始感知遮罩 + 受試者對抗損失 + EEG-文本對比對齊」三目標聯合預訓練之 ~150M 參數 Transformer 基礎模型（SAPL-EEG），於 6 語料 1.5M 樣本聯集上 pretrain，於 held-out 受試者上跨受試者開放詞彙 BLEU-1 較最佳基準高 ≥ 4 pp。

---

## 一、功能需求維度（Functional Requirements）

本系統服務於 [[B04_LEM_system]] §7a 所述之**非侵入式語音 BCI 研究者**——其面對的核心痛點是 [[L04_LEM_Eval_Pretraining_Feedback_Failure]] 所揭示的「跨受試者塌陷至 ~0.11 標準化準確率」與 [[F22_LEM_Pretraining_Objective]] 通用 SSL 目標於想像語音任務平原化（DVI ≈ 7.2–7.6）兩大病灶。系統交付**兩項可量化價值**：（a）一個於 6 語料聯集上預訓練之 SAPL-EEG 權重檢查點，使其他研究團隊可於自家語音解碼任務上 fine-tune（門檻降低，符合 [[F24_LEM_Post_Pretraining_Deployment]] 之 setup-agnostic 部署目標）；（b）一份「三目標聯合 vs 留一目標」消融證據，回答 [[F22_LEM_Pretraining_Objective]] 五範式分化中「語音感知與跨受試者不變性能否同時透過 SSL 達成」此尚未被回答的方法學問題。次要使用者為 [[F25_LEM_Evaluation_Benchmarking]] 所述之 LEM 基準維護者（[[P118_Brain4FMs]]），SAPL-EEG 之 BCI-IV-2a / TUH 泛化結果直接可整合進其 2026 標準切分。

## 二、系統架構維度（System Architecture）

**核心領域邏輯（純運算）**：（1）多語料統一前處理流水線（resample 至 256 Hz、64 ch ICA、phoneme-onset annotation、subject-level split），對應 [[F20_LEM_Pretraining_Data_Engineering]] 之資料規範化模組；（2）Spatio-Temporal Transformer encoder（~150M 參數、criss-cross attention、rotary embeddings），其 channel-as-sentence tokenization 直接源自 [[P124_Channel-as-Sentence_Tokenization]] 與 [[P116_BIOT]]；（3）三損失聯合最佳化器（L_mask + L_subj-adv + L_text-CL，含 GRL 排程），屬 [[F22_LEM_Pretraining_Objective]] Theme 1+3 hybrid 與 [[P144_NeuroLM]] gradient-reversal 對齊的新型組合。**外部依賴（基礎設施）**：4×H100 GPU 節點預訓練、單 A100 微調、Whisper-Forced-Aligner 多語言音素對齊管線、凍結之多語言文本編碼器、6 個公開語料下載／同步、Brain4FMs 級 BCI-IV-2a / TUH 評估基準介面。**邊界控制**：[[F23_LEM_Channel_Flexibility]] 之 setup-agnosticism 透過可變通道 adapter 處理 16/23/64/128 ch 異質性；不引入 [[P164_FOOOF]] / [[F26_LEM_Backbone_Architecture]] 灰盒設計，刻意保守於 Transformer 黑盒以孤立「預訓練配方」為唯一變因。

## 三、工程過程維度（Engineering Process）

本需求橫跨完整 SDLC：**資料工程**（2 個月：6 語料下載、強制對齊、subject-level split、annotation 釋出作為 corpus contribution）→ **預訓練實驗**（4 個月、3 次運行 × 700 H100h，含一次架構除錯、一次主結果、一次消融）→ **下游微調 + 評估**（3 個月、含 RQ2 主結果、RQ3 leave-one-objective-out、RQ4 BCI-IV-2a/TUH 泛化）→ **寫作 + 修訂**（3 個月、目標 NeurIPS / ICLR / Nature Machine Intelligence）。**SDLC 不尋常風險（皆已記於 step8 §Risk Assessment）**：（R1）GRL 對抗損失訓練不穩定（[[P144_NeuroLM]] 之 gradient-reversal 對齊本身即有此先例，需排程預熱）；（R2）部分語料缺音素級標註，需自建 Whisper-Forced-Aligner 管線（屬 [[F20_LEM_Pretraining_Data_Engineering]] 「F → A 回饋線斷裂」之症狀延伸）；（R3）3 次預訓練運行嚴格預算上限，無 hyperparameter sweep 空間，依賴 [[P135_LaBraM]] + CLIP informed defaults；（R4）基準 [[P135_LaBraM]] / [[P144_NeuroLM]] / [[P123_CBraMod]] 於多語料聯集上重訓可能未達原論文數字，須與原作者郵件聯絡並明確標註 footnote。本流程屬 [[B04_LEM_system]] §6 回饋線 #1（F → C 預訓練配方）的具體修復試點。

---

## 2D Intuitive Seeds（2D 直覺種子）

> ⚠️ 本段為 LLM 初步直覺，可能含幻覺；正式版在 Step 3 / 5 / 6 完成，屆時會在 `_seed_corrections.md` 記錄差異。

### DDD Seed（需求 × 架構）

預估 3 個 Bounded Context（界限上下文）：（i）**Pretraining Data Pipeline**（負責 6 語料同化 + 強制對齊 + subject-level split）、（ii）**Foundation Model Training**（三目標聯合最佳化、含 GRL 排程與骨幹 forward）、（iii）**Evaluation & Benchmark Harness**（fine-tune、BLEU/BCI-IV-2a/TUH 評估、消融比對）。三者透過 Anti-Corruption Layer（防腐層）解耦——資料側不知模型側，模型側不知評估指標細節（derived from [[F20_LEM_Pretraining_Data_Engineering]] + [[F22_LEM_Pretraining_Objective]] + [[F25_LEM_Evaluation_Benchmarking]]）。

↩️ Refined in `step3_ddd_model.md` §Phase B (Bounded Contexts) / §Phase C (Aggregate Roots) / §Phase G (Seed Correction); see `_seed_corrections.md` § "DDD Seed → step3_ddd_model.md" for full diff. Notable change: Step 0 之 ACL 預測於 Step 3 被推翻（採 L1 級別，ACL 屬 L2 機制）。

### DevOps Seed（架構 × 過程）

CI/CD 拓樸應為「資料品管 + 模型 reproducibility」雙管齊下：每次 commit 觸發小規模 smoke pretrain（10K 樣本子集，驗證三損失不爆炸）+ subject-level split 防洩漏單元測試；夜間批次跑完整 ablation 子集。主要風險點：GRL 不穩定須有 early-stop 與 loss-curve 監控告警；資料同化階段須有 hash-based 去重快取以避免 700 H100h 重跑（derived from [[P144_NeuroLM]] + [[F20_LEM_Pretraining_Data_Engineering]] + step8 Risk R1/R3）。

↩️ Refined in `step5_devops_strategy.md` §Phase A (4 層測試金字塔) / §Phase B (trunk-based deployment + 8-stage CI/CD pipeline) / §Phase C (9 個健康度指標 + DORA Four Key Metrics) / §Phase D (Seed Correction); see `_seed_corrections.md` § "DevOps Seed → step5_devops_strategy.md" for full diff. Notable change: Seed 之「夜間 CI 跑完整 ablation」於 Step 5 精修為「H100 cluster 主團隊 scheduled job」（CI 不跑 700 H100h 級實驗）。

### Agile Seed（需求 × 過程）

預估 12 個月 ÷ 2 週 sprint ≈ **26 sprints**，主軸三大 epic：E1 資料工程（sprint 1–4）、E2 預訓練與消融（sprint 5–18，含 3 次 700 H100h 運行各佔 ~4 sprints）、E3 微調 + 評估 + 寫作（sprint 19–26）。主要 story 依賴鏈：「音素對齊就緒 → 三目標聯合可訓 → 主結果產出 → 消融結果產出 → 泛化檢驗」為單線關鍵路徑（critical path），任一前序若延遲將整體後推（derived from [[F22_LEM_Pretraining_Objective]] + step8 §IN-scope timeframe）。

↩️ Refined in `step6_sprint_plan.md` §Phase A (Story Sequencing) / §Phase B (Sprint Plan) / §Phase D (Seed Correction); see `_seed_corrections.md` § "Agile Seed → step6_sprint_plan.md" for full diff. Notable change: Step 0 之「音素對齊為 critical path 首環」預測於 Step 6 被推翻（採資料下載為首環）；epic 數由 3 改 4；關鍵路徑量化為 11 環。
