---
session_id: "20260510"
topic: "Towards Practical EEG to Language Decoding: State of the Art and Trends"
date: "2026-05-10"
step: 8
selected_gap: "GAP_001"
dropped_gaps: ["GAP_002", "GAP_003"]
research_questions: 4
hypotheses: 3
---

# Hypothesis Specification / 假說規格書

> **Topic / 研究主題:** Towards Practical EEG to Language Decoding — State of the Art and Trends
> **Selected Gap / 選定缺口:** **GAP_001** — Speech-Aligned EEG Foundation Models with Cross-Subject Pretraining Objectives
> **Dropped Gaps / 放棄缺口:** GAP_002 (Cueless Naturalistic Continuous-Speech Benchmark; composite 4.00), GAP_003 (Clinical-Population Transfer; composite 4.10)
> **Date / 日期:** 2026-05-10

## Executive Summary / 總覽摘要

This research targets the central methodological barrier diagnosed by the anchor systematic review (4 May 2026): EEG foundation models trained with generic self-supervised objectives (LaBraM, NeuroLM, CBraMod, EEGFormer, BrainBERT) plateau on imagined-speech decoding because their pretraining ignores the **transient, articulatory-temporal structure of speech production** and lacks **explicit cross-subject invariance**. We propose **SAPL-EEG (Speech-Aligned Population-scale EEG-Language model)** — a Transformer-based foundation model jointly optimized via three pretraining objectives: (i) phoneme-onset-aware masked spectrogram modeling, (ii) subject-adversarial domain-invariant representation learning, and (iii) EEG-text contrastive alignment over a curated 1.5M-sample multi-corpus union (Chisco + 3M-CPSEED + Thinking-Out-Loud + ChineseEEG + KARA-ONE + ArEEG). The study will demonstrate that combining all three objectives delivers measurably better cross-subject open-vocabulary decoding than each ablation alone and than current generic-pretraining baselines (LaBraM, NeuroLM, CBraMod).

本研究針對錨點系統性綜述（2026 年 5 月 4 日）所診斷的核心方法學障礙：以通用自監督目標訓練的 EEG 基礎模型（LaBraM、NeuroLM、CBraMod、EEGFormer、BrainBERT）於想像語音解碼上達到平原，因其預訓練忽略**語音產出之短暫、發音時序結構**，且缺乏**明確的跨受試者不變性**。我們提出 **SAPL-EEG（Speech-Aligned Population-scale EEG-Language model）**——一種基於 Transformer 的基礎模型，透過三項預訓練目標聯合最佳化：(i) 音素起始感知的遮罩頻譜建模、(ii) 受試者對抗式域不變表徵學習、(iii) 跨 1.5M 樣本多語料聯集（Chisco + 3M-CPSEED + Thinking-Out-Loud + ChineseEEG + KARA-ONE + ArEEG）的 EEG-文本對比對齊。本研究將證明三項目標聯合使用，於跨受試者開放詞彙解碼上之表現明確優於各單一消融與現有通用預訓練基準（LaBraM、NeuroLM、CBraMod）。

The expected contribution is twofold: (1) an empirical demonstration that the cross-subject "Complexity Trap" identified by the anchor (DVI ≈ 7.2–7.6 plateau) is closable through speech-aware + subject-invariant pretraining, not merely through more data or more parameters; (2) a publicly released SAPL-EEG checkpoint that other research groups can fine-tune for their own speech-decoding tasks, lowering the entry barrier for non-invasive speech BCI work. The work directly addresses anchor §VII.A "Generalization Crisis and the Path to Foundation Models" and §VIII "Conclusion" recommendation (1) "leveraging Self-Supervised Foundation Models to distill universal neural representations from massive unlabeled corpora."

預期貢獻有二：(1) 實證展示錨點所識別之跨受試者「複雜度陷阱」（DVI ≈ 7.2–7.6 平原）可透過語音感知 + 受試者不變預訓練關閉，而非單純透過更多資料或更多參數；(2) 公開釋出 SAPL-EEG 檢查點供其他研究團隊微調至自己的語音解碼任務，降低非侵入式語音 BCI 工作之門檻。本研究直接回應錨點 §VII.A「泛化危機與基礎模型之路」與 §VIII「結論」建議 (1)「利用自監督基礎模型從大規模未標註語料蒸餾通用神經表徵」。

---

## Selected Gap Summary / 選定缺口摘要

**Gap ID:** GAP_001
**Type / 類型:** Methodological (primary), Integration (secondary)
**Priority Score / 優先分數:** 4.40 (severity 5 + novelty 4 + feasibility 4)

GAP_001 identifies that no existing paper combines (a) population-scale EEG pretraining (DVI ≥ 8.0), (b) speech-aware pretraining objectives (e.g., phoneme-onset-aligned masking), and (c) explicit cross-subject invariance objectives. The result: foundation-model gains saturate well below the level achieved on motor imagery or sleep staging because generic pretraining has no inductive bias for phonological encoding (JiangEtAl2024a, JiangEtAl2024b) and no mechanism to overcome cross-subject distribution shift (NietoEtAl2022, ZhangEtAl2024 cross-subject collapse to ~0.11 normalized accuracy). DuanEtAl2023 (DeWave) and LiuEtAl2024 (EEG2TEXT) attempt speech alignment but neither evaluates cross-subject transfer at scale; WangEtAl2025b (NeuroTTT) explicitly diagnoses the misalignment problem but applies test-time training rather than redesigning pretraining.

GAP_001 識別出無任何現有論文結合 (a) 族群級 EEG 預訓練（DVI ≥ 8.0）、(b) 語音感知預訓練目標（如音素起始對齊遮罩）、(c) 明確跨受試者不變性目標。結果：基礎模型增益於遠低於運動想像或睡眠分期所達水準時飽和，因通用預訓練無音韻編碼之歸納偏置（JiangEtAl2024a、JiangEtAl2024b），亦無克服跨受試者分布偏移之機制（NietoEtAl2022、ZhangEtAl2024 跨受試者塌陷至約 0.11 標準化準確率）。DuanEtAl2023（DeWave）與 LiuEtAl2024（EEG2TEXT）嘗試語音對齊但皆未於規模上評估跨受試者遷移；WangEtAl2025b（NeuroTTT）明確診斷不匹配問題但採測試期訓練而非重新設計預訓練。

### Gap Selection Rationale / 缺口選擇理由

GAP_001 was locked over the alternatives because: (1) **GAP_002** (Cueless Benchmark, composite 4.00) is closer to a dataset-paper contribution and would require running a new EEG study with ~50 subjects — primarily an empirical/wet-lab project rather than a model-development project; (2) **GAP_003** (Clinical-Population Transfer, composite 4.10) has the highest severity but feasibility=2, requiring established clinical-neurology partnerships, multi-year IRB pathways, and access to ALS/locked-in patient cohorts that are out of reach for a single-paper contribution from a typical computational lab. GAP_001 has the strongest balance of severity, novelty, and tractability — it can be executed entirely on existing public corpora with standard A100/H100 GPU resources, while still addressing the anchor review's central methodological diagnosis.

GAP_001 較替代選項優先鎖定，理由：(1) **GAP_002**（無提示基準，綜合分 4.00）較接近資料集論文貢獻，需執行新的 ~50 受試者 EEG 研究——主要為實證／濕實驗計畫而非模型開發計畫；(2) **GAP_003**（臨床族群遷移，綜合分 4.10）嚴重性最高，但可行性 = 2，需既有臨床神經學合作、多年 IRB 路徑、與一般計算實驗室難以取得的 ALS／閉鎖患者世代。GAP_001 於嚴重性、新穎性、可處理性間達最強平衡——可完全於現有公開語料配合標準 A100/H100 GPU 資源執行，同時回應錨點綜述之核心方法學診斷。

---

## Research Questions / 研究問題

### RQ1 (Feasibility): Can a single Transformer-based EEG foundation model be jointly pretrained on a 1.5M-sample multi-corpus union with three simultaneous objectives (phoneme-onset masked modeling, subject-adversarial loss, EEG-text contrastive alignment) without training instability or objective interference? / 單一 Transformer 基礎 EEG 模型能否於 1.5M 樣本多語料聯集上以三項目標（音素起始遮罩建模、受試者對抗損失、EEG-文本對比對齊）聯合預訓練而不出現訓練不穩定或目標干擾？

This is the logical starting point because multi-objective training is known to be unstable when objectives compete for capacity. A positive answer establishes that the proposed pretraining recipe is even buildable. A negative answer would force a sequential or curriculum-based redesign. Success criterion: training loss curves on each of the three objectives stabilize (no oscillation > 10% over the final 20% of training) and the joint validation loss reaches a plateau within the compute budget (≤ 3000 H100-hours).

此為邏輯起點，因多目標訓練於目標競爭容量時已知不穩定。正面答案確立所提預訓練配方至少可建。負面答案將迫使序列或課程式重新設計。成功標準：三項目標各自之訓練損失曲線於最後 20% 訓練中震盪 < 10% 並穩定，聯合驗證損失於計算預算內（≤ 3000 H100 小時）達平原。

### RQ2 (Primary Outcome): What is the cross-subject open-vocabulary EEG-to-text decoding performance of SAPL-EEG when fine-tuned on Chisco / Thinking-Out-Loud / 3M-CPSEED held-out subjects, compared to LaBraM, NeuroLM, CBraMod, DeWave, and EEG2TEXT baselines? / SAPL-EEG 於 Chisco／Thinking-Out-Loud／3M-CPSEED 留存受試者上微調後之跨受試者開放詞彙 EEG-to-text 解碼效能，相對 LaBraM、NeuroLM、CBraMod、DeWave、EEG2TEXT 基準為何？

This is the field's central unanswered question and the direct test of whether the gap is closable. Held-out subjects (10% of each corpus, never seen during pretraining) directly measure cross-subject transfer. Multiple metrics: BLEU-1/2/4 for open-vocabulary, normalized accuracy for closed-set, mean retrieval rank for embedding similarity.

此為本領域核心未解問題，直接測試缺口能否關閉。留存受試者（各語料 10%，預訓練中從未見過）直接測量跨受試者遷移。多項指標：BLEU-1/2/4 用於開放詞彙、標準化準確率用於封閉集、平均檢索排名用於嵌入相似度。

### RQ3 (Ablation/Mechanism): Which of the three pretraining objectives — phoneme-onset masking, subject-adversarial loss, EEG-text contrastive alignment — contributes most to the cross-subject performance gain, as measured by leave-one-objective-out ablation? / 三項預訓練目標——音素起始遮罩、受試者對抗損失、EEG-文本對比對齊——何者對跨受試者效能增益貢獻最大，以留一目標消融衡量？

A mechanism question. The answer determines whether future foundation-model work should prioritize speech-awareness, subject-invariance, or text alignment. If one objective dominates, the recipe simplifies; if all three contribute roughly equally, the design space is genuinely multi-dimensional.

機制問題。答案決定未來基礎模型工作應優先語音感知、受試者不變性、或文本對齊。若一項目標主導，配方簡化；若三項貢獻大致相等，設計空間確實為多維。

### RQ4 (Transfer/Generalization): Does SAPL-EEG transfer beyond the speech-decoding tasks it was trained on — specifically, does it match or exceed LaBraM/CBraMod on the BCI Competition IV-2a motor-imagery benchmark and TUH abnormal-EEG benchmark, demonstrating that speech-aligned pretraining does not sacrifice generic EEG capability? / SAPL-EEG 是否能遷移至訓練之外的任務——特別是於 BCI Competition IV-2a 運動想像基準與 TUH 異常 EEG 基準上能否匹敵或超越 LaBraM/CBraMod，證明語音對齊預訓練不犧牲通用 EEG 能力？

A generalization question that addresses a likely reviewer concern: "By specializing for speech, did you lose generic EEG capability?" The expected answer is "no" — speech-alignment adds inductive bias without removing general representational capacity, but this must be empirically demonstrated.

泛化問題，回應可能的審稿者疑慮：「透過專門化於語音，是否失去通用 EEG 能力？」預期答案為「否」——語音對齊增加歸納偏置而不移除通用表徵能力，但須實證展示。

---

## Hypotheses / 假說

### Primary Hypothesis (H1) — derived from RQ2 / 主要假說（H1）——源自 RQ2

**H0 (Null / 虛無假說):**

SAPL-EEG, when fine-tuned on held-out subjects from Chisco / Thinking-Out-Loud / 3M-CPSEED, achieves cross-subject open-vocabulary BLEU-1 (averaged across the three corpora) less than or equal to the best-performing baseline (max of LaBraM-FT, NeuroLM-FT, CBraMod-FT, DeWave, EEG2TEXT) by less than 4 percentage points.

SAPL-EEG 於 Chisco／Thinking-Out-Loud／3M-CPSEED 留存受試者上微調後，跨受試者開放詞彙 BLEU-1（三語料平均）不超過最佳基準（LaBraM-FT、NeuroLM-FT、CBraMod-FT、DeWave、EEG2TEXT 之最大值）超過 4 個百分點。

**H1 (Alternative / 對立假說):**

SAPL-EEG, when fine-tuned on held-out subjects from Chisco / Thinking-Out-Loud / 3M-CPSEED, achieves cross-subject open-vocabulary BLEU-1 (averaged across the three corpora) at least 4 percentage points higher than the best-performing baseline (max of LaBraM-FT, NeuroLM-FT, CBraMod-FT, DeWave, EEG2TEXT).

SAPL-EEG 於 Chisco／Thinking-Out-Loud／3M-CPSEED 留存受試者上微調後，跨受試者開放詞彙 BLEU-1（三語料平均）至少高於最佳基準 4 個百分點。

**Expected Direction & Magnitude / 預期方向與幅度:**

Direction: SAPL-EEG > all baselines on cross-subject transfer. Magnitude justification: (a) DuanEtAl2023 (DeWave) reports BLEU-1 ≈ 30% on within-subject ZuCo decoding, with cross-subject performance not formally reported but estimated from analogous EEG2TEXT work at ≈ 6.4%; (b) the gap between within-subject and cross-subject is therefore ~24 percentage points, leaving substantial headroom; (c) DfossezEtAl2023 demonstrated that contrastive pretraining alone reduces cross-subject SNR penalty by ~30% on speech *perception*; we conservatively expect a fraction of this gain on the harder *production* task. The 4-percentage-point threshold for H1 is set conservatively at one-third of the DfossezEtAl2023 effect to account for task-difficulty difference.

方向：SAPL-EEG > 所有基準於跨受試者遷移。幅度依據：(a) DuanEtAl2023（DeWave）報告於 ZuCo 受試者內解碼上 BLEU-1 ≈ 30%，跨受試者效能未正式報告但從類似 EEG2TEXT 工作估算約 6.4%；(b) 受試者內與跨受試者間之差距約 24 個百分點，留有顯著上升空間；(c) DfossezEtAl2023 證明僅對比預訓練即可於語音*知覺*上減少跨受試者 SNR 損失約 30%；我們保守預期此增益之一部分於較難之*產出*任務。H1 之 4 百分點門檻保守設定為 DfossezEtAl2023 效果之三分之一，以考量任務難度差異。

**Suggested Statistical Approach / 建議統計方法:**

Permutation test on the BLEU-1 difference distribution (resampled across held-out subjects within each corpus, then meta-analyzed across corpora using inverse-variance weighting). One-sided test (we predict SAPL-EEG > baselines), α = 0.05, with Bonferroni correction for the 5 baseline comparisons (effective α = 0.01). 95% bootstrap confidence intervals reported alongside the p-value.

於 BLEU-1 差異分布上進行置換檢定（於各語料留存受試者內重抽樣，再以逆變異加權跨語料元分析）。單尾檢定（預測 SAPL-EEG > 基準），α = 0.05，配合 5 個基準比較之 Bonferroni 校正（有效 α = 0.01）。連同 p 值報告 95% 自助信賴區間。

### Secondary Hypothesis (H2) — derived from RQ3 / 次要假說（H2）——源自 RQ3

**H0:** Removing any single pretraining objective from SAPL-EEG (i.e., the no-phoneme-mask, no-subject-adversarial, or no-text-contrastive ablation) does not significantly degrade cross-subject BLEU-1 (within ±2 percentage points of full SAPL-EEG).

**H0:** 從 SAPL-EEG 移除任一預訓練目標（即無音素遮罩、無受試者對抗、或無文本對比之消融）不會顯著降低跨受試者 BLEU-1（於完整 SAPL-EEG 之 ±2 百分點內）。

**H1:** At least one ablation (specifically, removing subject-adversarial loss) degrades cross-subject BLEU-1 by ≥ 2 percentage points compared to full SAPL-EEG; the remaining two objectives (phoneme-onset masking, text-contrastive alignment) contribute additively.

**H1:** 至少一項消融（特別是移除受試者對抗損失）使跨受試者 BLEU-1 較完整 SAPL-EEG 降低 ≥ 2 百分點；其餘兩項目標（音素起始遮罩、文本對比對齊）貢獻為加性。

**Suggested Statistical Approach:** Three-way ANOVA on ablation-condition main effects with held-out-subject as random effect; planned contrasts for each ablation vs. full model; partial η² for effect-size reporting.

**建議統計方法：** 於消融條件主效果上進行三因子 ANOVA，以留存受試者為隨機效果；對每個消融 vs. 完整模型進行計畫對比；報告偏 η² 為效果量。

### Secondary Hypothesis (H3) — derived from RQ4 / 次要假說（H3）——源自 RQ4

**H0:** SAPL-EEG underperforms LaBraM and CBraMod on at least one of {BCI Competition IV-2a motor-imagery accuracy, TUH abnormal-EEG macro-F1} by more than 2 percentage points, indicating that speech-alignment trades off against generic EEG capability.

**H0:** SAPL-EEG 於 {BCI Competition IV-2a 運動想像準確率、TUH 異常 EEG macro-F1} 中至少一項上低於 LaBraM 與 CBraMod 超過 2 百分點，顯示語音對齊與通用 EEG 能力存在取捨。

**H1:** SAPL-EEG matches LaBraM and CBraMod on both benchmarks within ±2 percentage points (statistical equivalence), demonstrating that speech-aligned pretraining adds capability without subtracting generic representational power.

**H1:** SAPL-EEG 於兩項基準上皆與 LaBraM 與 CBraMod 等效（±2 百分點內），證明語音對齊預訓練增加能力而不減損通用表徵能力。

**Suggested Statistical Approach:** Two one-sided tests (TOST) for equivalence at ±2 pp margin, α = 0.05; reported per benchmark.

**建議統計方法：** 雙單尾檢定（TOST）於 ±2 pp 邊界檢定等效性，α = 0.05；逐基準報告。

---

## Scope Boundaries / 範圍界定

### IN Scope / 範圍內

| Dimension / 維度 | Specification / 規格 |
|-----------------|---------------------|
| **Population / 族群** | Neurotypical adults whose EEG appears in 6 public corpora: Chisco, 3M-CPSEED, Thinking-Out-Loud, ChineseEEG, KARA-ONE, ArEEG. ≈ 350 unique subjects total across corpora. / 健康成人，其 EEG 出現於 6 個公開語料：Chisco、3M-CPSEED、Thinking-Out-Loud、ChineseEEG、KARA-ONE、ArEEG。跨語料合計約 350 位獨特受試者。 |
| **Intervention / Method / 介入/方法** | SAPL-EEG: Transformer encoder (~150M params), pretrained jointly via (i) phoneme-onset-aligned masked spectrogram modeling, (ii) subject-adversarial domain-invariant loss, (iii) EEG-text CLIP-style contrastive alignment with a frozen multilingual text encoder. / SAPL-EEG：Transformer 編碼器（~150M 參數），透過 (i) 音素起始對齊之遮罩頻譜建模、(ii) 受試者對抗式域不變損失、(iii) 與凍結多語言文本編碼器之 EEG-文本 CLIP 式對比對齊聯合預訓練。 |
| **Comparison / Control / 對照/控制** | Six baselines: LaBraM-FT, NeuroLM-FT, CBraMod-FT, DeWave, EEG2TEXT (re-trained on the same 1.5M union for fair comparison), and an EEGNet-Transformer trained from scratch. / 六項基準：LaBraM-FT、NeuroLM-FT、CBraMod-FT、DeWave、EEG2TEXT（於相同 1.5M 聯集上重新訓練以求公平比較）、與從頭訓練之 EEGNet-Transformer。 |
| **Primary Outcome / 主要結果** | Cross-subject open-vocabulary BLEU-1 on held-out 10% subjects from Chisco / Thinking-Out-Loud / 3M-CPSEED. / 於 Chisco／Thinking-Out-Loud／3M-CPSEED 留存 10% 受試者上之跨受試者開放詞彙 BLEU-1。 |
| **Secondary Outcomes / 次要結果** | (a) BLEU-2/BLEU-4 (sentence-level); (b) Normalized accuracy on Chisco 39-class semantic decoding; (c) Mean rank of correct sentence in retrieval setup; (d) Ablation: leave-one-objective-out BLEU-1; (e) Generalization: BCI-IV-2a motor-imagery accuracy, TUH abnormal-EEG macro-F1. / (a) BLEU-2/4（句層級）；(b) Chisco 39 類語義解碼之標準化準確率；(c) 檢索設置中正確句子之平均排名；(d) 消融：留一目標 BLEU-1；(e) 泛化：BCI-IV-2a 運動想像準確率、TUH 異常 EEG macro-F1。 |
| **Setting / 場域** | Computational study; pretraining on a 4×H100 GPU node; fine-tuning and evaluation on a single A100. All public-data, no human-subject collection. / 計算研究；預訓練於 4×H100 GPU 節點；微調與評估於單一 A100。全公開資料，無人類受試者收集。 |
| **Design / 設計** | Pretraining + downstream fine-tuning + ablation study + generalization benchmark. Mixed within/between-corpus held-out evaluation with subject-level (not trial-level) splits. / 預訓練 + 下游微調 + 消融研究 + 泛化基準。混合語料內／語料間留存評估，採受試者級（非試驗級）切分。 |
| **Timeframe / 時間框架** | 12 months total: 2 months data preparation + 4 months pretraining (3 runs × 700 H100-hours) + 3 months fine-tuning + ablation + 3 months writing/revision. / 共 12 個月：2 個月資料準備 + 4 個月預訓練（3 次運行 × 700 H100 小時）+ 3 個月微調 + 消融 + 3 個月寫作／修訂。 |

### OUT Scope / 範圍外

| Exclusion / 排除項目 | Rationale / 學術理由 |
|---------------------|---------------------|
| **Clinical populations (ALS, locked-in, aphasia, stroke)** / 臨床族群（ALS、閉鎖、失語、中風） | The cross-subject foundation-model question can be answered on neurotypical data alone; clinical transfer is GAP_003, a follow-on study requiring established clinical-neurology partnerships, multi-year IRB pathways, and patient recruitment infrastructure that are out of reach for the planned compute-only contribution. / 跨受試者基礎模型問題可單憑神經典型資料回答；臨床遷移為 GAP_003，後續研究需既有臨床神經學合作、多年 IRB 路徑、與計畫內純計算貢獻無法企及的患者招募基礎建設。 |
| **Cueless / VEP-confound-free protocols** / 無提示／無 VEP 干擾協定 | All target corpora use visual cues; addressing the cue confound requires new data collection, which is GAP_002. The model can still be evaluated on cued data — the cross-subject question is independent of the cue confound. / 所有目標語料使用視覺提示；處理提示干擾需新資料收集，即 GAP_002。模型仍可於提示型資料上評估——跨受試者問題與提示干擾問題獨立。 |
| **Invasive recordings (ECoG, sEEG, intracranial)** / 侵入式紀錄（ECoG、sEEG、顱內） | The PICO is non-invasive scalp EEG. Invasive data has fundamentally different signal characteristics and would require a separate model architecture; including it would dilute the contribution. Invasive performance from MetzgerEtAl2023 / WillettEtAl2023 serves only as ceiling reference, not a target. / PICO 為非侵入式頭皮 EEG。侵入式資料訊號特性根本不同，需另立模型架構；納入將稀釋貢獻。MetzgerEtAl2023／WillettEtAl2023 之侵入式效能僅作天花板參考，非目標。 |
| **Real-time / online deployment** / 即時／線上部署 | Pretraining and offline evaluation are sufficient to demonstrate the methodological contribution; real-time considerations (latency, streaming inference, calibration time at first use) are deployment engineering and properly belong to a translation paper. / 預訓練與離線評估足以展示方法學貢獻；即時考量（延遲、串流推論、首次使用之校準時間）屬部署工程，正當歸屬於轉譯論文。 |
| **Hyperparameter exhaustive search beyond 3 pretraining runs** / 超參數窮盡搜尋超過 3 次預訓練運行 | Each pretraining run consumes ~700 H100-hours (≈ $7,000 cloud cost or ~3 weeks of dedicated cluster time). Three runs are budgeted: one to debug the architecture, one for the main result, one for an ablation. Full hyperparameter sweeps would require 10× this budget and are not feasible for a typical academic compute grant. Initial hyperparameters chosen via informed defaults from LaBraM (JiangEtAl2024a) + CLIP. / 每次預訓練運行消耗約 700 H100 小時（約 $7,000 雲端成本或約 3 週專屬叢集時間）。預算為三次運行：一次除錯架構、一次主要結果、一次消融。完整超參數搜尋需 10 倍此預算且於一般學術計算補助下不可行。初始超參數採 LaBraM（JiangEtAl2024a）+ CLIP 之資訊式預設。 |
| **Languages outside {English, Mandarin, Persian, Arabic}** / 上述四語言以外語言 | The 6 corpora cover these 4 languages; broader linguistic coverage requires recruiting datasets in other languages, which doesn't yet exist at scale. The 4 languages are sufficient to test cross-language generalization within scope. / 6 個語料涵蓋此 4 語言；更廣語言覆蓋需招募其他語言資料集，於規模上尚未存在。4 語言足以於範圍內測試跨語言泛化。 |
| **Comparison against commercial speech-BCI products** / 與商業語音 BCI 產品比較 | No commercial non-invasive speech BCI exists at the relevant performance level; comparison to invasive medical-device products (e.g., Neuralink) is irrelevant for a non-invasive-only study. / 不存在相關效能水準之商業非侵入式語音 BCI；與侵入式醫療器材產品（如 Neuralink）比較對非侵入式專屬研究無關。 |

### Scope Rationale / 範圍邏輯

The IN scope is the smallest set of choices required to test H1 with a fair comparison to existing baselines. Six corpora are required to reach DVI ≥ 8.0; six baselines are required because the field has not consolidated around a single state-of-the-art (LaBraM dominates generic EEG, NeuroLM dominates multi-task, CBraMod dominates structural, DeWave/EEG2TEXT dominate speech-text alignment) — omitting any one would invite reviewer pushback. The OUT scope removes four extensions (clinical, cueless, invasive, real-time) that each individually warrant a separate paper, plus two practical limits (compute budget, languages). The result is a study that is ambitious in methodological contribution (the joint three-objective recipe is novel) but narrowly scoped in deliverables (one model, one main result, one ablation, one generalization check). This is the right shape for a venue like NeurIPS / ICLR / Nature Machine Intelligence — methodologically sharp, empirically rigorous, and reproducible from public data alone.

IN 範圍是測試 H1 並與現有基準公平比較所需之最小選擇集。需要 6 個語料以達 DVI ≥ 8.0；需要 6 個基準，因本領域未收斂於單一 SOTA（LaBraM 主導通用 EEG、NeuroLM 主導多任務、CBraMod 主導結構性、DeWave／EEG2TEXT 主導語音-文本對齊）——遺漏任一將招致審稿者質疑。OUT 範圍移除四項延伸（臨床、無提示、侵入、即時），各自值得單獨論文，加上兩項實務限制（計算預算、語言）。結果是一項方法學貢獻雄心勃勃（三目標聯合配方為新穎）但交付物範圍狹窄（一個模型、一個主要結果、一個消融、一個泛化檢查）的研究。這是 NeurIPS／ICLR／Nature Machine Intelligence 等場域之正確形狀——方法學銳利、實證嚴謹、可從公開資料獨立重現。

---

## Conceptual Framework / 概念框架

```
  ┌────────────────────────────────────────────────────────────────────┐
  │                  SAPL-EEG Pretraining Pipeline                     │
  │                                                                    │
  │  Multi-corpus union (1.5M samples, 350+ subjects, 4 languages)     │
  │  ┌──────┬──────┬───────┬──────────┬──────────┬───────┐             │
  │  │Chisco│TOL   │3M-    │ChineseEEG│KARA-ONE  │ArEEG  │             │
  │  │      │      │CPSEED │          │          │       │             │
  │  └───┬──┴───┬──┴───┬───┴────┬─────┴────┬─────┴───┬───┘             │
  │      └──────┴──────┴────────┴──────────┴─────────┘                 │
  │                              │                                     │
  │                              ▼                                     │
  │   ┌────────────────────────────────────────────────┐               │
  │   │   Standardization: 64ch resample, 256Hz, ICA,  │               │
  │   │   epoch alignment + phoneme-onset annotations  │               │
  │   └────────────────────┬───────────────────────────┘               │
  │                        │                                           │
  │                        ▼                                           │
  │   ┌────────────────────────────────────────────────┐               │
  │   │  Spatio-Temporal Transformer Encoder           │               │
  │   │  (~150M params, criss-cross attention,         │               │
  │   │   rotary position embeddings,                  │               │
  │   │   variable-channel adapters)                   │               │
  │   └────────────────────┬───────────────────────────┘               │
  │                        │                                           │
  │       ┌────────────────┼────────────────┐                          │
  │       ▼                ▼                ▼                          │
  │   ┌────────┐     ┌──────────────┐   ┌──────────┐                   │
  │   │L_mask  │     │L_subj-adv    │   │L_text-CL │                   │
  │   │Phoneme │     │Subject       │   │EEG-Text  │                   │
  │   │-onset  │     │adversarial   │   │contrastive│                   │
  │   │spectro │     │GRL+classifier│   │CLIP-style│                   │
  │   │mask    │     │              │   │          │                   │
  │   └────────┘     └──────────────┘   └──────────┘                   │
  │       │                │                │                          │
  │       └────── L_total = αL_mask + βL_adv + γL_text ──┘             │
  │                                                                    │
  └────────────────────────────────────────────────────────────────────┘

  ┌────────────────────────────────────────────────────────────────────┐
  │                   Downstream Evaluation                            │
  │                                                                    │
  │   Held-out subjects (10% per corpus) → Fine-tune → Test            │
  │                                                                    │
  │   Tasks:                                                           │
  │     (a) Open-vocab EEG-to-text → BLEU-1/2/4                        │
  │     (b) 39-class semantic (Chisco) → Acc_norm                      │
  │     (c) Retrieval rank → mean rank                                 │
  │     (d) Generalization: BCI-IV-2a, TUH abnormal                    │
  │                                                                    │
  │   Baselines: LaBraM-FT, NeuroLM-FT, CBraMod-FT, DeWave,            │
  │              EEG2TEXT, EEGNet-Transformer-from-scratch              │
  └────────────────────────────────────────────────────────────────────┘
```

The architecture choice (criss-cross attention from CBraMod + rotary embeddings) is deliberately conservative — published 2024–2025 EEG foundation models have already validated these components separately. The novelty is in the **joint pretraining objective**, not in inventing a new backbone. This minimizes the risk that performance differences are due to architecture confounds rather than the pretraining recipe.

架構選擇（取自 CBraMod 之交叉注意力 + 旋轉嵌入）刻意保守——2024–2025 已發表之 EEG 基礎模型已分別驗證這些元件。新穎性在於**聯合預訓練目標**，而非發明新骨幹。此最小化效能差異歸因於架構干擾而非預訓練配方之風險。

---

## Risk Assessment / 風險評估

| Risk / 風險 | Likelihood / 可能性 | Impact / 影響 | Mitigation / 緩解策略 |
|------------|-------------------|-------------|---------------------|
| **Phoneme-onset annotations unavailable for all corpora** (Thinking-Out-Loud and KARA-ONE provide trial markers but not phoneme-level alignment) / 部分語料無音素起始標註 | High | High | Use forced alignment from a multilingual G2P + Whisper-Forced-Aligner pipeline; release annotations as a corpus contribution. Validation: hand-check 200 random alignments against waveforms for the corpora with audio. / 使用多語言 G2P + Whisper-Forced-Aligner 管線之強制對齊；釋出標註作為語料貢獻。驗證：對有音訊之語料隨機抽 200 個對齊與波形手檢。 |
| **Subject-adversarial loss training instability** (gradient reversal layers are notoriously unstable; could collapse representations) / 受試者對抗損失訓練不穩定 | Medium | High | Use scheduled GRL coefficient (linear warmup over 20% of training); fall back to subject-batchnorm or DANN-lite if instability persists. Pre-test on a 10K-sample subset before full pretraining. / 使用排程 GRL 係數（前 20% 訓練線性預熱）；若仍不穩，退回受試者批次正規化或 DANN-lite。完整預訓練前先於 10K 樣本子集預測試。 |
| **Compute budget overrun** (3 × 700 H100-hours = 2100; if first run debugs longer, budget is exceeded) / 計算預算超支 | Medium | Medium | Reserve 20% buffer (≈ 500 additional H100-hours); use gradient checkpointing and FlashAttention-3 to stay within memory; plan a smaller "ablation-only" run on 50% data if needed. / 保留 20% 緩衝（≈ 500 額外 H100 小時）；使用梯度檢查點與 FlashAttention-3 以保持於記憶體內；必要時計畫於 50% 資料上之較小「僅消融」運行。 |
| **Baselines (DeWave, EEG2TEXT) hard to reproduce on multi-corpus union** (originals trained on single dataset; cross-corpus retraining may not reach published numbers) / 基準難以於多語料聯集上重現 | Medium | Medium | Cite original-paper numbers with explicit "as reported on dataset X" footnote; supplement with our re-trained version on the union for fair comparison. Engage original authors via email if reproduction substantially deviates. / 引用原論文數字並明確「於資料集 X 上報告」註腳；以聯集重訓版本補充以求公平比較。若重現大幅偏離，透過電郵聯絡原作者。 |
| **H1 fails — SAPL-EEG does not exceed best baseline by 4 pp** / H1 失敗 | Low–Medium | High (but informative) | Re-position the paper as "negative result + diagnosis" — what does the failure tell us about the limits of self-supervised pretraining for speech? Combined with H2 ablations, even a null H1 yields publishable methodological insight. Pre-register the negative-result framing on OSF before main run. / 將論文重新定位為「負面結果 + 診斷」——失敗告訴我們關於語音之自監督預訓練極限的什麼？結合 H2 消融，即使 H1 為虛無亦產生可發表之方法學洞見。主要運行前於 OSF 預註冊負面結果框架。 |

---

## Gap-to-Hypothesis Traceability / 缺口到假說追溯

| Element / 元素 | Source / 來源 | Evidence / 證據 |
|---------------|--------------|----------------|
| RQ1 (feasibility of joint training) | GAP_001 description (no paper combines 3 objectives) | Step 7 evidence: WangEtAl2025b, JiangEtAl2024b — no precedent |
| RQ2 (cross-subject performance) | GAP_001 + SOTA Theme 4 + cross-subject collapse evidence | NietoEtAl2022 cross-subject 0.00, ZhangEtAl2024 cross-subject 0.11, JiangEtAl2024a/b limited speech transfer |
| RQ3 (ablation/mechanism) | GAP_001 secondary type (Integration) | Three-component hypothesis requires factor decomposition |
| RQ4 (generalization) | Anticipated reviewer concern — speech-vs-generic tradeoff | LaBraM (JiangEtAl2024a) and CBraMod (WangEtAl2024a) report strong generic results |
| H1 direction (SAPL > baselines) | DfossezEtAl2023 cross-subject contrastive pretraining gain (~30% on perception) | Reported in step5_full_text/DfossezEtAl2023.md |
| H1 magnitude (≥ 4 pp BLEU-1) | DuanEtAl2023 DeWave BLEU-1 ≈ 30% within-subject; conservative 1/3 of DfossezEtAl2023 effect | Quantitative anchor: Step 6 SOTA Theme 4 Key Results |
| H2 direction (subject-adversarial dominates) | DfossezEtAl2023 demonstrates contrastive cross-subject; Lee et al. domain-adversarial work in motor-imagery transfer | Empirical inference from step5_full_text/DfossezEtAl2023.md + literature on domain adaptation |
| H3 direction (no generic-capability tradeoff) | LaBraM/CBraMod published TUH/BCI-IV results | step5_full_text/JiangEtAl2024a.md, step5_full_text/WangEtAl2024a.md |
| IN: Population (350 subjects, 4 languages) | Multi-corpus union required for DVI ≥ 8.0 | anchor §IV.A High-Volume Cluster threshold |
| IN: Pretraining objective (3 components) | GAP_001 description | each component ties to one of the gap's three (a/b/c) sub-elements |
| OUT: Clinical populations | GAP_003 feasibility=2 + ethics timeline | step7 GAP_003 priority score |
| OUT: Cueless protocols | GAP_002 requires new data collection | step7 GAP_002 description |
| OUT: Invasive recordings | PICO defines non-invasive scope | step0 PICO Population |
| OUT: Real-time deployment | Engineering scope, not methodology | standard practice for foundation-model papers (NeurIPS/ICLR convention) |

---

> **🛑 Checkpoint 4: 護城河最終確認 / Moat Final Confirmation**
>
> Audit IN/OUT scope:
>
> 1. **Every OUT exclusion has an academically defensible rationale.** Each OUT row above cites either a sibling gap (GAP_002, GAP_003) or the original PICO. ✓
> 2. **Scope matches available resources.** 4×H100 cluster, 12 months, 6 public corpora — feasible for a typical computational lab with grant access. ✓
> 3. **Hypotheses are testable.** H1 has a quantitative threshold (≥ 4 pp BLEU-1), a named statistical test (permutation + Bonferroni), and a falsification criterion. ✓
>
> 確認 IN/OUT 範圍：
>
> 1. **每個 OUT 排除皆有可學術辯護之理由。** 上述每行 OUT 皆引用兄弟缺口（GAP_002、GAP_003）或原 PICO。✓
> 2. **範圍符合可用資源。** 4×H100 叢集、12 個月、6 個公開語料——對有補助之一般計算實驗室可行。✓
> 3. **假說可測試。** H1 有量化門檻（≥ 4 pp BLEU-1）、具名統計檢定（置換 + Bonferroni）、可證偽標準。✓
>
> **Possible adjustments at this checkpoint / 此檢查點可能之調整:**
> - Tighten or relax the 4 pp threshold (if your prior is more/less aggressive than DfossezEtAl2023-derived estimate)
> - Drop a baseline if you don't have access to it (DeWave codebooks aren't fully open)
> - Reduce to 4 corpora if compute is tighter than budgeted
> - Add a cueless validation set if you can collect one (would partially address GAP_002)
>
> **可能調整：**
> - 收緊或放寬 4 pp 門檻（若你的先驗較 DfossezEtAl2023 推估更激進／保守）
> - 若無法取得 DeWave 碼本，移除一項基準
> - 若計算較預算更緊，減至 4 語料
> - 若可收集，加入無提示驗證集（將部分回應 GAP_002）
>
> **To proceed, reply: "Scope approved" or specify adjustments.**
> **請回覆：「範圍核准」或指明調整項目。**

---

**Files / 檔案:** `step8_hypothesis_specification.md`
**Next step / 下一步:** Review `step8_journal_recommendations.md` (next), then `/research-write`
