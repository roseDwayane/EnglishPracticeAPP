# Knowledge Anchors — SAPL-EEG（語音對齊族群級 EEG-語言基礎模型）

> **來源範圍（locked scope）**：`20_Knowledge/40-Body/B04_LEM_system.md` + 其透過 `[[ ]]` 直接遞移引用且實際存在於知識庫的卡片
> **掃描卡片數**：53（B04 根節點 1 + Lines 5 + Planes 8 + Points 39）
> **過濾後保留**：35（評分 ≥ 1，分數 0 之卡片省略）
> **錨定假說**：`10_Research/20260510_eeg-to-language-decoding-sota/step8_hypothesis_specification.md`（H1：SAPL-EEG 跨受試者開放詞彙 BLEU-1 高於最佳基準 ≥ 4 pp）

## 高度相關（score 3）

- `[[B04_LEM_system]]` — LEM 作為 3D 操作系統的頂層體 MOC，串接 7 個面、10 條線、50+ 點；直接定義本實作的領域範圍（path: `20_Knowledge/40-Body/B04_LEM_system.md`）
- `[[F20_LEM_Pretraining_Data_Engineering]]` — Plane A 預訓練資料工程，定義「多源資料配比 × 規模 × ablation 缺席」的核心問題；對應 SAPL-EEG 之 6 語料 1.5M 樣本聯集設計（path: `20_Knowledge/30-Planes/F20_LEM_Pretraining_Data_Engineering.md`）
- `[[F22_LEM_Pretraining_Objective]]` — Plane C 預訓練目標，五大範式分化所在；SAPL-EEG 三目標（音素遮罩 + 受試者對抗 + 文本對比）正是此面之新型聯合方案（path: `20_Knowledge/30-Planes/F22_LEM_Pretraining_Objective.md`）
- `[[F23_LEM_Channel_Flexibility]]` — Plane D 通道彈性架構，跨 6 語料異質通道（16/23/64/128 ch）必經之 setup-agnostic 設計（path: `20_Knowledge/30-Planes/F23_LEM_Channel_Flexibility.md`）
- `[[F24_LEM_Post_Pretraining_Deployment]]` — Plane E 後預訓練 / 部署，定義 held-out subject fine-tune 流程與跨受試者漂移處理（path: `20_Knowledge/30-Planes/F24_LEM_Post_Pretraining_Deployment.md`）
- `[[F25_LEM_Evaluation_Benchmarking]]` — Plane F 評估與基準，定義 BLEU / Cohen's κ / Brain4FMs 切分等評估規範；SAPL-EEG 主結果指標源自此面（path: `20_Knowledge/30-Planes/F25_LEM_Evaluation_Benchmarking.md`）
- `[[P135_LaBraM]]` — Theme 3 VQ + Masked-Token 範式開山，是 SAPL-EEG 的主要基準之一（LaBraM-FT）（path: `20_Knowledge/10-Points/P135_LaBraM.md`）
- `[[P144_NeuroLM]]` — Theme 4 自迴歸 + EEG/文本詞表合併 + 對抗 gradient-reversal 對齊；是 SAPL-EEG「受試者對抗損失」的直接靈感來源與基準（path: `20_Knowledge/10-Points/P144_NeuroLM.md`）
- `[[P123_CBraMod]]` — Theme 2 raw-MAE + criss-cross attention，是 SAPL-EEG 骨幹採用之注意力結構與主要基準（CBraMod-FT）（path: `20_Knowledge/10-Points/P123_CBraMod.md`）
- `[[P147_REVE]]` — 證明「資料規模 × 4D 物理位置編碼 > 架構巧思」；SAPL-EEG 採 1.5M 樣本聯集設計直接受其啟發（path: `20_Knowledge/10-Points/P147_REVE.md`）
- `[[P145_NeuroTTT]]` — 測試期訓練處理跨受試者漂移；SAPL-EEG 範圍說明書明確將「主動於預訓練中處理跨受試者不變性」與此區隔（path: `20_Knowledge/10-Points/P145_NeuroTTT.md`）
- `[[P146_PRISM]]` — 部署端跨受試者修補方案；同樣作為「下游修補 vs 預訓練改造」的對照基線（path: `20_Knowledge/10-Points/P146_PRISM.md`）
- `[[P152_TUEG]]` — 1.5 TB 開放臨床 EEG 語料，所有 LEM 的事實主幹預訓練資料；SAPL-EEG 多語料聯集中之核心來源（path: `20_Knowledge/10-Points/P152_TUEG.md`）

## 中度相關（score 2）

- `[[F21_LEM_Neural_Tokenizer]]` — Plane B 神經分詞器，雖然 SAPL-EEG 採用 raw 頻譜遮罩而非 VQ，但需理解「為何不採」（path: `20_Knowledge/30-Planes/F21_LEM_Neural_Tokenizer.md`）
- `[[F26_LEM_Backbone_Architecture]]` — Plane G 序列建模骨幹，SAPL-EEG 採 Transformer + criss-cross attention 屬黑盒骨幹（path: `20_Knowledge/30-Planes/F26_LEM_Backbone_Architecture.md`）
- `[[A08_LEM_Cross_Domain_Import]]` — LEM 從 LLM/LSM/LVM 跨域借鑑的總圖，SAPL-EEG 的「EEG-text contrastive alignment」直接借自 CLIP（path: `20_Knowledge/20-Lines/A08_LEM_Cross_Domain_Import.md`）
- `[[L04_LEM_Eval_Pretraining_Feedback_Failure]]` — 領域元缺陷：7 條應有回饋線 6 條斷裂；SAPL-EEG 須主動於預訓練階段對齊評估目標以修復回饋 #1（path: `20_Knowledge/20-Lines/L04_LEM_Eval_Pretraining_Feedback_Failure.md`）
- `[[P114_BENDR]]` — Theme 1 CPC 對比預測編碼開山，SAPL-EEG 之 EEG-text contrastive 損失承接此譜系（path: `20_Knowledge/10-Points/P114_BENDR.md`）
- `[[P116_BIOT]]` — Channel-as-Sentence Tokenization 開創者，SAPL-EEG 之通道處理採類似設計（path: `20_Knowledge/10-Points/P116_BIOT.md`）
- `[[P124_Channel-as-Sentence_Tokenization]]` — LEM 通道彈性事實標準；SAPL-EEG 採取此方案處理 6 語料異質通道（path: `20_Knowledge/10-Points/P124_Channel-as-Sentence_Tokenization.md`）
- `[[P113_4D_Physical_Positional_Encoding]]` — REVE 4D 物理位置編碼，作為通道嵌入的對照方案（path: `20_Knowledge/10-Points/P113_4D_Physical_Positional_Encoding.md`）
- `[[P137_MAE]]` — 視覺 MAE 開山，SAPL-EEG 之「音素起始感知遮罩頻譜建模」承接 MAE 譜系（path: `20_Knowledge/10-Points/P137_MAE.md`）
- `[[P115_BEiT]]` — BEiT 兩階段 VQ 配方，被 LaBraM 移植；作為 SAPL-EEG 為何「不採 VQ」的對照（path: `20_Knowledge/10-Points/P115_BEiT.md`）
- `[[P126_CoMET]]` — Hybrid 對比 + 遮罩混合範式，SAPL-EEG 多目標聯合訓練之先例（path: `20_Knowledge/10-Points/P126_CoMET.md`）
- `[[P118_Brain4FMs]]` — 2026 LEM 標準切分基準；SAPL-EEG 之 BCI-IV-2a / TUH 泛化評估與其相容（path: `20_Knowledge/10-Points/P118_Brain4FMs.md`）
- `[[P148_SingLEM]]` — 單通道 LEM 路線，作為「為何 SAPL-EEG 採多通道」的對照（path: `20_Knowledge/10-Points/P148_SingLEM.md`）
- `[[P80_AudioPaLM]]` — LSM 詞表合併範式，是 NeuroLM「EEG/文本詞表合併」的源頭，亦間接啟發 SAPL-EEG 之文本對齊（path: `20_Knowledge/10-Points/P80_AudioPaLM.md`）

## 低度相關（score 1）

- `[[P134_LEM_Scaling_Law]]` — GAP_001 對應之 scaling law 缺口；SAPL-EEG 雖未求解 scaling law，但其 1.5M 樣本設計與 3000 H100h 預算屬此面（path: `20_Knowledge/10-Points/P134_LEM_Scaling_Law.md`）
- `[[P155_S4]]` / `[[P156_HiPPO]]` / `[[P157_Mamba]]` / `[[P158_Mamba_2]]` — SSM 系譜；SAPL-EEG 採 Transformer 骨幹，此譜系作為「為何不採 SSM」之背景知識（path: `20_Knowledge/10-Points/P155_S4.md` 等）
- `[[P161_EEGMamba]]` / `[[P162_State_Mamba]]` / `[[P163_MPSS]]` / `[[P163b_STHMA]]` — EEG Mamba 三方對立；對照 SAPL-EEG 之黑盒 Transformer 路線（path: `20_Knowledge/10-Points/P161_EEGMamba.md` 等）
- `[[P164_FOOOF]]` / `[[A09_FOOOF_to_SSM_Mapping]]` / `[[D15_LEM_Whitebox_vs_Greybox_vs_Blackbox_SSM]]` — 灰盒 FOOOF-SSM 路線，是本 satellite 另一條平行研究路線，SAPL-EEG 不採（path: `20_Knowledge/10-Points/P164_FOOOF.md` 等）
- `[[E12_LEM_Interpretability_Plan_A_vs_B]]` / `[[P165_CBM]]` / `[[P166_TCAV]]` / `[[P170_MambaLRP]]` / `[[P169_NAM]]` / `[[P172_NoBottleneckCBM]]` / `[[P173_IB_CBM]]` — 可解釋性 Plan A/B；SAPL-EEG 未列入主要交付，但屬未來延伸（path: `20_Knowledge/20-Lines/E12_LEM_Interpretability_Plan_A_vs_B.md` 等）
- `[[P167_CEBRA]]` — CLIP 對比學習在 neural data 的移植，與 SAPL-EEG 之 EEG-text contrastive 有概念類比（path: `20_Knowledge/10-Points/P167_CEBRA.md`）
- `[[P171_Jamba]]` — Hybrid Mamba-Transformer 骨幹；可能作為未來骨幹替代方案的對照（path: `20_Knowledge/10-Points/P171_Jamba.md`）
- `[[P171_Jamba]]` / `[[P33_AIMv2]]` / `[[P42_DINOv3]]` — LLM/LVM scaling 與骨幹參考點；SAPL-EEG 之 150M 參數規模選擇參考此譜（path: `20_Knowledge/10-Points/P33_AIMv2.md` 等）
- `[[P103_SoundStream]]` / `[[P110_X-Codec]]` — LSM codec 譜系；SAPL-EEG 不採 codec，但屬背景對照（path: `20_Knowledge/10-Points/P103_SoundStream.md` 等）

---

**Hard Requirement 檢核**：
- ✅ 至少一張卡片 score = 3（實際有 13 張）
- ✅ 至少三張卡片 score ≥ 1（實際保留 35 張）
- ✅ 假說已成功錨定至 LEM Plane A/C/D/E/F + Theme 1–4 範式代表 + 跨域借鑑線
