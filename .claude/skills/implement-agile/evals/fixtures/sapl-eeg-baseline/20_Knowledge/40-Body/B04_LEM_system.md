---
schema_version: "1.0"
id: B04_LEM_system
type: body
name: LEM System MOC — 大型腦波模型(Large EEG Model)作為 3D 操作系統
description: "把 LEM 當成可運作、可迭代、可被重新組裝的機器,而非五個範式的並列。本檔回答 7 個體診斷問題,並把 7 個面、10 條線、50+ 個點串接成單一系統圖(v1.10:新增 F26 Backbone + A09 / D15 / E12 三線 + 17 張 P 卡)。**領域元缺陷**(8 條應有回饋線中 7 條斷裂或新生缺席)是本檔最重要的觀察,直接論證 [[GAP_001]] / [[GAP_002]] / [[GAP_003]] 不是隨機選的,而是回饋失靈的具體症狀。"
asjc: [1702, 1706, 1711, 2805]
asjc_label: [AI, CS-Apps, Signal-Processing, Cognitive-Neuroscience]
cpc: []
cpc_label: []
tags: [LEM, EEG, BCI, foundation-model]
domain: [AI, Neuroscience]
field: [LEM, EEG, BCI]
status: stable
created: datetime.date(2026, 5, 5)
updated: 2026-05-22
parent:
parts: []
depends_on: []
caused_by: []
causes: []
related_lines: [A08_LEM_Cross_Domain_Import, L04_LEM_Eval_Pretraining_Feedback_Failure, A09_FOOOF_to_SSM_Mapping, D15_LEM_Whitebox_vs_Greybox_vs_Blackbox_SSM, E12_LEM_Interpretability_Plan_A_vs_B]
related_planes: [F20_LEM_Pretraining_Data_Engineering, F21_LEM_Neural_Tokenizer, F22_LEM_Pretraining_Objective, F23_LEM_Channel_Flexibility, F24_LEM_Post_Pretraining_Deployment, F25_LEM_Evaluation_Benchmarking, F26_LEM_Backbone_Architecture]
related_body: [B92_Four_Large_Models_Comparative_System, B93_EEG_to_Language_Decoding_Programme, B99_Research_Programme_Roadmap]
body_role: descriptive
modules: [F20_LEM_Pretraining_Data_Engineering, F21_LEM_Neural_Tokenizer, F22_LEM_Pretraining_Objective, F23_LEM_Channel_Flexibility, F24_LEM_Post_Pretraining_Deployment, F25_LEM_Evaluation_Benchmarking, F26_LEM_Backbone_Architecture]
feedback_loops: []
aliases: [40-Body/lem_system, lem_system, 40-Body/feedback_loop_audit, feedback_loop_audit, 40-Body/cross_domain_import_table, cross_domain_import_table, B04_LEM_feedback_loop_audit, B04_LEM_cross_domain_import_table]
---
# LEM System MOC — 大型腦波模型(Large EEG Model)作為 3D 操作系統

> **頂層體 MOC**:把 LEM 當成可運作、可迭代、可被重新組裝的機器,而非五個範式的並列。本檔回答 7 個體診斷問題,並把 7 個面、10 條線、50+ 個點串接成單一系統圖(v1.10:新增 F26 Backbone + A09 / D15 / E12 三線 + 17 張 P 卡)。**領域元缺陷**(8 條應有回饋線中 7 條斷裂或新生缺席)是本檔最重要的觀察,直接論證 [[GAP_001]] / [[GAP_002]] / [[GAP_003]] 不是隨機選的,而是回饋失靈的具體症狀。

---

## 1. 核心目標

從未標註的多源 EEG 訊號中學出**可遷移**、**通道彈性**、**部署現場可適應**的通用神經表徵,使下游臨床(癲癇 / 睡眠 / 異常 / 阿茲海默)、BCI(運動想像 / P300 / SSVEP)、affective computing(情緒 / 工作負荷)等任務只需少量標註即可達 SOTA,**並在跨受試者 / 跨設備 / 跨站點漂移下保持效用**。

最後一句是**LEM 與 LLM/LVM 的本質差異**——EEG 訊號的非穩態與個體變異遠高於文本與圖像,這個生物物理事實使 Module E 後預訓練 / 部署不能只是 LLM 的 fine-tune 機制移植,而需要 EEG 特化的 subject / device / site 適應方法論。

---

## 2. 主要模組(面)

| 模組 | 名稱 | 對應面 MOC | LEM 與 LLM 對齊度 |
|------|------|-----------|------------------|
| **A** | 預訓練資料工程 | [[30-Planes/Plane_A-Pretraining_Data_Engineering]] | 中(類似但資料更稀缺) |
| **B** | 神經分詞器(**可選**) | [[30-Planes/Plane_B-Neural_Tokenizer]] | LLM 必選、LEM 在爭辯([[GAP_003]]) |
| **C** | 預訓練目標 | [[30-Planes/Plane_C-Pretraining_Objective]] | 高(借自 LLM/LSM/LVM 的 SSL 範式) |
| **D** | 通道彈性架構 | [[30-Planes/Plane_D-Channel_Flexibility]] | 低(LEM 領域原創,無同構) |
| **E** | 後預訓練 / 部署 | [[30-Planes/Plane_E-Post_Pretraining_Deployment]] | 中低(借鑑空間最大) |
| **F** | 評估與基準 | [[30-Planes/Plane_F-Evaluation_Benchmarking]] | 低(回饋失靈的核心) |
| **G** | **序列建模骨幹** | [[F26_LEM_Backbone_Architecture\|Plane G: LEM Backbone Architecture]] | 中(SSM 系譜全套借自 LLM/LSM,但**生物物理 anchor 是 LEM 原創**) |

**注意 Module B 是「可選」的**——它存在於 Theme 3/4 的路線(LaBraM / NeuroLM 體系),不存在於 Theme 1/2 的路線(BENDR / REVE 體系)。**這個「可選」本身是 LEM 與 LLM 的最大架構差異**:LLM 一定要 tokenizer(沒 tokenizer 沒 next-token prediction),LEM 還在爭辯要不要(GAP_003 仲裁前不可定論)。

**Module G 是 v1.10 新增**(2026-05-22)。之前 backbone 知識藏在 Module C 預訓練目標內部和通用 [[F01_Architecture]] 裡;從 SSM 系譜 ([[P156_HiPPO]] → [[P155_S4]] → [[P157_Mamba]] → [[P158_Mamba_2]]) 進入 EEG 領域並出現 [[P163_MPSS]]/[[P162_State_Mamba]]/[[P163b_STHMA]]/[[P161_EEGMamba]] 三方對立 ([[D15_LEM_Whitebox_vs_Greybox_vs_Blackbox_SSM]]) 後,backbone 已成為獨立的設計軸,需要拉出來單獨成模組。Module G 與 Module C 互鎖——**backbone 的因果性/雙向性決定能用哪些 SSL loss、SSL loss 反過來限制 backbone 設計**(例:[[P162_State_Mamba]] 的 pattern alignment 需要 backbone 暴露 A 矩陣)。

---

## 3. 模組順序(前置 vs 後置)+ 依賴圖

```
                              ┌─────────────────────────────────────────────────┐
                              │                                                 │
                              ↓                                                 │
   [A: 資料] ──→ [B: 分詞器(可選)] ──→ [G: backbone] ──→ [C: 預訓練目標] ──→ [D: 通道彈性] ──→ [E: 後預訓練]
       │              │                  │  ↑                  │                  │                │
       │              │                  │  └─ 互鎖(雙向)──────┘                  │                │
       │              │                  │                                        │                │
       └──────────────┴──────────────────┴───── [F: 評估與基準] ──────────────────┴────────────────┘
                                                       ↑
                                                       │
                                                       └── 反向回饋(目前領域回饋失靈,GAP_001 是直接後果)
```

### 模組依賴規則

- **A → C**:資料規模直接限制 C 的可行範式([[P114_BENDR|BENDR]] 1.5 TB 才能做對比、[[P147_REVE|REVE]] 61k h 才能驗證 raw-MAE 的 scaling)
- **A → B**:多源資料 → codebook 必須夠大才能涵蓋多樣性
- **B → C**(條件式):有 B 才能跑 Theme 3/4(token-MLM / AR);沒 B 跑 Theme 1/2(CPC / raw-MAE)
- **A → G**:資料規模決定 backbone 規模化潛力上限;SSM 系譜的線性 O(L) 在長序列 EEG(30 秒以上 epoch)上才顯出相對 Transformer 的優勢
- **B → G**(條件式):有 B(離散 token)→ backbone 可吃 token 序列(可選 GPT 風格 AR);沒 B(連續 raw patch)→ backbone 必須直接消化 raw signal([[P147_REVE|REVE]] / [[P162_State_Mamba|State Mamba]] / [[P163b_STHMA|STHMA]] 路線)
- **G ↔ C 互鎖**(本版本新加):**backbone 的因果性 / 雙向性 / 動態性反向限制 SSL loss 的選擇空間**——
  - 單向 [[P157_Mamba|Mamba]] backbone → 只能做 next-token AR(Theme 4)
  - bidirectional [[P161_EEGMamba|BiMamba]] backbone → 可做 masked-token / contrastive(Theme 1-3)
  - 灰盒 [[P162_State_Mamba|State Mamba]] backbone → 額外解鎖 pattern alignment pretext(對齊 transition matrix 本身)
  - 白盒 [[P163_MPSS|MPSS]] backbone → 不需 SSL,直接 EM 風格估計
- **C → D**:遮罩 vs 自迴歸決定能否做 zero-shot 多任務(D 的選擇空間受 C 限制)
- **G → D**(本版本新加):多通道 backbone 設計直接決定 D 的實作邊界——[[P162_State_Mamba|State Mamba]] 的 `A^c` 跨通道矩陣 / [[P163b_STHMA|STHMA]] 解耦 spatial-temporal scan / [[P161_EEGMamba|EEGMamba]] 的 ST-Adaptive convolution 都同時是 Module G 與 Module D 的混合設計
- **D → E**:setup-agnostic 程度直接決定 E 階段能否跨 montage 部署
- **F → 全部(回饋)**:評估結果應該回頭修改 A/B/G/C/D/E 配方;**這條回饋線是 LEM 領域目前最缺的**(見 §6)。**新加的 G 模組目前在這條回饋線上是最薄弱的**——backbone 選擇還沒有對應的標準化評估規範(無公認「backbone faithfulness benchmark」),這是 v1.10 揭露的 LEM 結構性新缺口

---

## 4. 各模組 I/O

| 模組 | 輸入 | 輸出 |
|------|------|------|
| A 資料 | 公開 EEG 資料集([[P152_TUEG|TUEG]] + 92 資料集等)+ 私有臨床 archive | 統一格式 raw EEG patches(時長 × 通道 × 取樣率) |
| B 分詞器(可選) | A 的 raw patches | 離散 token 序列(K=8192 codebook id) |
| **G backbone** | A 的 raw patches **或** B 的 token,加上 3D 電極座標 / 頻譜 dual-domain embedding | 表徵 z ∈ R^(B×L×D) + 可訪問內部狀態(A 矩陣特徵值 / Δ 投影 / 注意力權重),供 C 計算 SSL loss、F 做歸因 |
| C 預訓練目標 | G 的表徵 z(以及內部狀態,若用 [[P162_State_Mamba|pattern alignment]] 等需要) | 預訓練後的 base 模型權重 |
| D 通道彈性 | C 的 base 模型 + 下游通道配置 | 可在任意 montage 上 forward 的部署模型 |
| E 後預訓練 | D 的部署模型 + 下游小資料 / 測試樣本 | 適應後模型權重 + zero-shot 預測 |
| F 評估 | E 的預測 + ground truth,**新加**:G 的內部狀態(供 [[P170_MambaLRP|MambaLRP]] / [[P166_TCAV|TCAV]] 跑可解釋性) | Cohen's κ / Bal-Acc / FLOP 投入 / scaling 點 / **可解釋性 metric**(新加:歸因 faithfulness、概念敏感度、A 矩陣與 [[P164_FOOOF|FOOOF]] 對應度) |

---

## 5. 模組間影響(交互與權衡)

### 五大核心權衡

**(a) B 的「Tokenizer 解耦 vs 端到端」決定 C 的成本結構**
- Theme 3/4 多一階段訓練(分詞器),但下游可重用
- Theme 1/2 一階段省訓練,但無法做 AR 多任務
- 仲裁:[[GAP_003]]

**(b) A 的規模 ↔ C 的架構巧思** — LEM 領域最重要的權衡軸
- [[P147_REVE|REVE]] 用 24× 資料量 + 簡單架構打贏 [[P123_CBraMod|CBraMod]] 的精巧架構
- 暗示「scale 取代架構」的 LLM 教訓在 EEG 也成立
- 但因 [[GAP_001]] 缺席,拐點未知 — 不知道資料規模在哪裡 plateau

**(c) D 的彈性程度 ↔ E 的部署成本**
- 採 [[4D Physical Positional Encoding]] 一勞永逸但需要電極座標元資料
- 採 [[Channel-as-Sentence Tokenization]] 簡單但下游通道名稱必須匹配
- 採 [[P148_SingLEM|SingLEM]] 單通道則 D 變得平凡但 E 階段需做通道聚合
- 仲裁:[[GAP_002]]

**(d) C 的範式 ↔ E 的能力上限**
- 只有 Theme 4(自迴歸)能做指令微調 → zero-shot 多任務
- Theme 2/3(遮罩線)目前做不到
- **這是「為什麼有人堅持做 NeuroLM」的根本理由**——儘管 NeuroLM 在純準確率上未必勝,但靈活性無人能及

**(e) F 的標準化 ↔ A/C 的可比較性**
- 沒 [[P118_Brain4FMs|Brain4FMs]] 之前每篇論文都用自家切分 → 「REVE 比 LaBraM 高 17%」是不是真實得不到驗證
- 直到 2026 年 [[P118_Brain4FMs|Brain4FMs]] 出現,跨範式對比才首次有意義
- **F 的成熟度直接決定其他面的可比較性**

---

## 6. 回饋循環(這是體最有 3D 特性的地方,**也是 LEM 領域最薄弱的地方**)

> 本節是 LEM 領域 2026 年的最高層觀察:三個具名 GAP_001 / 002 / 003 不是隨機列出,而是**回饋失靈這個元缺陷**的具體症狀。先給總覽表,再逐條稽核 7 條應有回饋線的「應然 vs 實際」與具體文獻證據,最後給統計總覽與優先修復順序。

### 7 條應有回饋線的稽核結果

| # | 回饋線 | 應然狀態(LLM 已實現) | LEM 實際狀態 | 對應缺口 |
|---|--------|--------------------|------------|----------|
| 1 | F 評估 → C 預訓練配方 | 基於統一基準結果迭代遮罩比例 / codebook size | **斷裂** | [[GAP_001]] |
| 2 | F 評估 → A 資料配比 | 發現各資料集擅勝下游後重新配比 | **斷裂** | 部分 [[GAP_001]] |
| 3 | E 部署 → A/C(現場 → 預訓練) | 部署中發現的 shift 模式回頭修改預訓練 | **新生**(PRISM/NeuroTTT 是初探) | LLM RLVR 移植目標 |
| 4 | C 範式 ↔ B 分詞器 | 預訓練目標訓壞應修改分詞器 K / D / 目標 | **斷裂** | [[GAP_003]] 副生效應 |
| 5 | F 評估 → D 通道策略 | 下游類型 → 通道策略的條件式設計 | **斷裂** | [[GAP_002]] |
| 6 | E 受試者外驗證 → A 收案 | 跨 subject 漂移大應引導下次收案 | **完全缺席** | 領域結構性缺陷 |
| 7 | C/D 設計 ↔ B codebook utilization | 利用率 / token entropy 應實時監控 | 部分存在但未公開 | 透明度問題 |

**七個應有回饋線中,六條目前斷裂**——這是 LEM 領域**最關鍵的元缺陷**,直接論證了三個具名 GAP 不是隨機列出而是回饋失靈的具體症狀。

### 為什麼回饋失靈是「體」未啟動的根本原因

「面 vs 體」的最大差異是 3D 動態 vs 2D 靜態。**回饋循環就是 3D 動態的具體表現**——它使靜態的面之間有時間關係。

LEM 目前 7 條回饋斷裂或新生缺席(v1.10:新加 #8 backbone benchmark 缺席) → 7 個面之間沒有時間關係 → **體不是 3D,是 2D 並列**。**這不是「LEM 還不成熟」這種空泛感嘆,而是可逐條稽核、可量化的具體缺陷**。

### 應有回饋線稽核(逐條)

#### 回饋線 #1: F 評估 → C 預訓練配方

**應然狀態**:基於統一基準結果迭代遮罩比例 / codebook size / 損失設計。

**LLM 領域已實現的範例**:lm-evaluation-harness + Chatbot Arena 提供持續訊號,使 LLM 預訓練社群每月都能根據新 benchmark 結果調整配方(例如 GPT-4 後預訓練資料配比的調整就是基於 MMLU / HumanEval 的回饋)。

**LEM 實際狀態**:**斷裂**。
- 每篇論文用自家配方,沒有共同回饋基準
- [[P147_REVE|REVE]] vs [[P135_LaBraM|LaBraM]] 的 17% 線性探測差距無法**乾淨歸因**(資料 / 架構 / PE 三變數同時改變)
- [[P118_Brain4FMs|Brain4FMs]] 2026 才剛開始填補

**具體證據**:
- SOTA 綜述 §Open Challenges 第 1 條:「no formal scaling laws yet established for LEMs」
- `LiuEtAl2026a`(EEG FM 綜述)明確將「lack of formal scaling laws」列為關鍵未解問題
- `KuruppuEtAl2025` 獨立指出同一缺口
- `LiEtAl2026c`(Standing on the Shoulders of Giants)呼籲系統性比較研究

**對應缺口**:[[GAP_001]] LEM Scaling Law

**修復路徑**:
1. 推動 [[P118_Brain4FMs|Brain4FMs]] 級標準切分(2026 已啟動)
2. 倡議 FLOP 報告(每篇 LEM 論文必報訓練 FLOPs)
3. 完成 [[GAP_001]] 的 IsoFLOP 三維 scaling 掃描

#### 回饋線 #2: F 評估 → A 資料配比

**應然狀態**:發現 SHHS / TUEG / OpenNeuro 在不同下游各擅勝場後重新配比,使預訓練資料策略基於「下游類型 → 資料來源」的精細配方。

**LLM 領域已實現的範例**:Common Crawl → The Pile → FineWeb 的演化是這條回饋線的標準範例 — 每代 LLM 都基於上一代下游表現調整資料配比(增加代碼比例、減少低品質網頁、增加多語言等)。

**LEM 實際狀態**:**斷裂**。
- [[P147_REVE|REVE]] 用 92 資料集但**無 ablation**——沒人知道哪個資料集對哪個下游最有貢獻
- [[P123_CBraMod|CBraMod]] 純 [[P152_TUEG|TUEG]] vs REVE 多源混合的對比中,「多源是否真的勝出」也是混淆比較

**具體證據**:
- REVE 論文沒有 leave-one-dataset-out ablation
- 沒有任何 LEM 論文系統地比較「TUEG-only」vs「TUEG + OpenNeuro」vs「TUEG + MOABB」等資料配方在不同下游的差異

**對應缺口**:部分對應 [[GAP_001]];也是獨立的「資料配比 ablation 缺席」缺口

**修復路徑**:
1. 開源 ablation 結果(包括失敗案例)
2. 在 [[GAP_001]] scaling 掃描中加入「資料來源軸」(不只變動資料規模,也變動資料來源組合)
3. 推動 LEM 領域的「資料 pareto 前沿」研究

#### 回饋線 #3: E 部署 → A/C(部署現場 → 預訓練)

**應然狀態**:部署中發現的 distribution shift 模式回頭修改預訓練。

**LLM 領域已實現的範例**:LLM 的 RLHF / RLVR 是這條回饋的標準形式 — 部署後收集的人類偏好 / 模型錯誤模式 → 重新訓練 → 改善後的模型。OpenAI 從 GPT-3.5 到 GPT-4 到 o1 的演化就是這條回饋線連續啟動的成果。

**LEM 實際狀態**:**新生但仍是「下游修補」而非「回到預訓練」**。
- [[P146_PRISM|PRISM]](2026)、[[P145_NeuroTTT|NeuroTTT]](2026)是初探,但都是「在下游側修補預訓練模型」
- 沒有任何 LEM 論文做過「部署現場 shift → 修改 [[P152_TUEG|TUEG]] 配比 → 重新預訓練」的閉迴路
- LLM RLVR 等價物在 EEG **完全缺席**

**具體證據**:
- SOTA 綜述 §6d 把 [[P146_PRISM|PRISM]] / [[P145_NeuroTTT|NeuroTTT]] 等歸為「**下游修補**」(test-time adaptation),而非「回到預訓練」
- 沒有任何論文展示「**現場 shift → 預訓練配比改 → 部署效能改**」的閉迴路

**對應缺口**:LLM RLVR 移植目標(§3 跨域借鑑表 #7);體 Module E 擴展

**修復路徑**:
1. 在 [[P144_NeuroLM|NeuroLM]] 後加 RLVR 階段,讓模型在 sleep / seizure 等可驗證下游做 CoT 推理
2. 建立「部署 shift 收集 → 預訓練資料補充」的標準工作流
3. 借鑑 LLM 的 `model card` + `dataset card` 文化,使 shift 模式可被社群追蹤

#### 回饋線 #4: C 範式 ↔ B 分詞器

**應然狀態**:預訓練目標訓壞應修改分詞器 K / D / 目標。

**LSM 領域已實現的範例**:[[P110_X-Codec|X-Codec]] (2024) 把 SSL 語意特徵注入 RVQ codec,**正是因為 EnCodec codec 的下游 LM 表現不佳** → 修改 codec 設計 → LM 表現提升。這是 codec ↔ LM 雙向回饋的範例。

**LEM 實際狀態**:**斷裂**。
- [[P135_LaBraM|LaBraM]] / [[P144_NeuroLM|NeuroLM]] 都用 K=8192 codebook,但**沒人測試過 K=4096 / K=16384 是否更好**(K ablation 完全缺席)
- 同一作者(Jiang)在 LaBraM 與 NeuroLM 都用 VQ,**未跨範式測試 codebook 設計**(是風格偏好而非實證依據)
- 沒有「raw-MAE 失敗 → 改去用 VQ」或「VQ 失敗 → 改去用 raw-MAE」的決策回饋

**具體證據**:
- LaBraM 與 NeuroLM 論文都沒有 codebook 大小的 ablation
- [[GAP_003]] 的核心混淆(REVE vs LaBraM 24× 資料差距)就是這條回饋斷裂的具體後果

**對應缺口**:[[GAP_003]] 副生效應;也是獨立的「分詞器設計回饋缺席」缺口

**修復路徑**:
1. 在 [[GAP_003]] head-to-head 比較中包含「同 backbone + 變 K」與「同 K + 變損失」雙向 ablation
2. 推動 codebook utilization / token entropy / perplexity 三件套的標準報告
3. 在 LEM 領域複製 LSM 的 X-Codec 思路:「分詞器 ↔ LM」雙向設計

#### 回饋線 #5: F 評估 → D 通道策略

**應然狀態**:發現特定下游類型適合特定通道處理後,在預訓練階段做對應決策(low-channel 下游 → 單通道訓練;high-channel 下游 → 多通道訓練)。

**LLM 領域對應**:Long context vs short context 的分流(YaRN / RoPE extension 處理 long、normal Transformer 處理 short)是類似分流的成熟做法。

**LEM 實際狀態**:**斷裂**。
- [[P148_SingLEM|SingLEM]] 主張在 6 個 MI / cognitive 任務上勝多通道——**無人複製、無人反駁**
- 「下游類型 → 通道策略」的條件式設計**完全缺席**
- 每個新 LEM 計畫仍盲目選「多通道」(因為傳統慣性)

**具體證據**:
- [[P148_SingLEM|SingLEM]] 論文發表後,沒有任何 follow-up 論文(無論獨立複製還是反駁)
- 沒有「在 sleep / seizure 用多通道、在 MI / 消費級用單通道」的 explicit 設計指引

**對應缺口**:[[GAP_002]]

**修復路徑**:
1. 完成 [[GAP_002]] SingLEM 複製研究(可行性 = 5/5,單 lab 6 個月可完成)
2. 在 [[P118_Brain4FMs|Brain4FMs]] 中加入「通道策略」對比基準
3. 制定「下游類型 → 通道策略」的條件式設計指引(基於 GAP_002 仲裁結果)

#### 回饋線 #6: E 受試者外驗證 → A 收案

**應然狀態**:跨 subject 漂移大應引導下次資料收案,使預訓練資料的人口統計分布與下游目標漂移結構對齊。

**醫療 AI 領域對應**:醫療 AI 的「持續學習」框架——部署中發現某類患者表現特別差 → 收更多此類患者資料 → 重新訓練。

**LEM 實際狀態**:**完全缺席**。
- 沒有任何 LEM 與臨床收案閉環
- [[P152_TUEG|TUEG]] 是 2016 年定型的歷史資料,**沒人在「TUEG 這幾類受試者表現特別差,該收更多此類」的邏輯下擴展**
- 每個 LEM 計畫都假設「資料是固定的歷史檔案」,而非「動態擴展的活資料庫」

**具體證據**:
- 沒有任何 LEM 論文做過「預訓練於 TUEG → 部署中發現某類患者(年輕 / 高頻干擾 / 特定設備)表現差 → 補充收案 → 重新預訓練 → 改善」的閉迴路
- iEEG 線停滯部分原因就是這條回饋完全沒啟動(沒有「BrainBERT 部署有限 → 收更多 iEEG → 訓更大 iEEG-FM」)

**對應缺口**:領域結構性缺陷,不只是演算法問題

**修復路徑**:
1. 推動 iEEG 公開語料倡議(5 年期工作)
2. 建立「部署 shift 監控 → 收案優先級」的工作流(類似醫療 AI 持續學習框架)
3. 推動 EEG 資料採集的標準化(IEEG-BIDS 擴展)使後續擴展容易整合

#### 回饋線 #7: C/D 設計 ↔ B codebook utilization

**應然狀態**:Codebook 利用率 / token entropy 應實時監控、回饋到分詞器設計。

**LSM 領域已實現的範例**:[[P103_SoundStream|SoundStream]] / EnCodec 訓練都報告 codebook utilization,並在文獻中討論 collapse 與重啟策略。

**LEM 實際狀態**:**部分存在但未公開報告**——使後續者無法借鑑。
- 部分論文(例如 [[P135_LaBraM|LaBraM]] 內部)做了 codebook utilization 監控,但**未在論文中公開**
- 透明度問題:後續者無法判斷分詞器是否健康
- 是回饋線中最容易修復的一條(只需報告慣例改變)

**具體證據**:
- LaBraM / NeuroLM / BrainRVQ 等論文沒有公開 codebook utilization / entropy 數字
- 沒人能判斷 K=8192 是否真的被充分利用,或是大量 entry 在 collapse

**對應缺口**:透明度問題

**修復路徑**:
1. 在 LEM 領域推動 codebook utilization / entropy / perplexity 的標準報告
2. 開源 codebook 視覺化工具(類似 LSM 領域的 token clustering 視覺化)
3. 在 [[GAP_003]] 比較中強制報告分詞器健康指標

#### 回饋線 #8: F 評估 ↔ G backbone(**v1.10 新增**;Module G 引入後新生但目前完全缺席)

**應然**:評估結果(Cohen's κ、faithfulness metric、A 矩陣與 [[P164_FOOOF|FOOOF]] 對應度)應該回頭調整 backbone 設計選擇——白盒程度、灰盒深度、是否 hybrid、A 矩陣分塊結構、Δ 投影約束等。**這條回饋線在 v1.10 前不存在**,因為 backbone 之前不是獨立模組;v1.10 拉出 Module G 後,這條回饋線**新生但完全缺席**——當前沒有任何公認的「backbone faithfulness benchmark」可以量化「白盒 vs 灰盒 vs 黑盒」哪個更值得投資。

**實際**:
- [[P163_MPSS|MPSS]] 用 source localisation 重建誤差自證;但這個 metric 對 [[P161_EEGMamba|EEGMamba]] 完全不適用——三方對立的三個 backbone **沒有共同評估維度**
- ICLR 2027 拒收統計透露的訊息:純黑盒 [[P161_EEGMamba|EEGMamba]] 風被審稿人以「不創新」拒——但這是**人為篩選機制**,不是 F 模組的標準化評估
- May21 dFOOOF-SSM 設計(我們自家在 [[_LAB]] 草地)預計加 **FOOOF-consistency metric** 與 **A 矩陣特徵值-FOOOF 參數對應度** 作為新型 backbone 評估指標——若驗證成功可在 2026 末成為第一個「灰盒 backbone benchmark」標準

**文獻證據**:
- [[F26_LEM_Backbone_Architecture]] §5「常見錯誤 F」直接引 ICLR 2027 拒收統計(24 accept / 51 reject)作為「為什麼回饋 #8 急需建立」的論證
- [[D15_LEM_Whitebox_vs_Greybox_vs_Blackbox_SSM]] 的「未收斂三點」全部都需要回饋線 #8 修復:灰多深才夠?哪些 prior 該 hard-wire?可解釋性測度該多嚴?

**修復路徑**:
1. **短期(2026 末)**:dFOOOF-SSM 自家設計若驗證,主動發布「FOOOF-A-matrix correspondence R² + MambaLRP faithfulness + TCAV concept sensitivity」三聯指標
2. **中期(2027)**:與 [[P118_Brain4FMs|Brain4FMs]] 整合,擴充為包含 backbone 評估的標準切分
3. **長期(2027+)**:社群協作建立「**EEG backbone benchmark suite**」——類似 LLM lm-evaluation-harness 但對 backbone 設計選擇做 ablation

---

### 統計總覽

| 回饋線 | 狀態 | 修復路徑類型 | 預期完成期 |
|--------|------|------------|----------|
| #1 F → C 預訓練配方 | 斷裂 | 算力 + 標準化 | 2026–2028 |
| #2 F → A 資料配比 | 斷裂 | 算力 + ablation | 2026–2028 |
| #3 E → A/C 部署→預訓練 | 新生但斷裂 | 跨域借鑑(RLVR)+ 算力 | 2027–2029 |
| #4 C ↔ B 分詞器 | 斷裂 | 算力 + 透明度 | 2026–2027 |
| #5 F → D 通道策略 | 斷裂 | 算力(GAP_002 仲裁) | 2026–2027 |
| #6 E → A 收案 | 完全缺席 | 結構性 / 倡議 | 2028+ |
| #7 C/D ↔ B 利用率 | 部分存在但未公開 | 透明度 | 2026 |
| **#8 F ↔ G backbone**(v1.10 新增) | **新生但完全缺席** | **新評估範式建立 + dFOOOF-SSM 試點** | **2026 末 – 2027** |

**最容易修復(2026 內可達)**:#7(只需報告慣例改變)、#5 部分(GAP_002 單 lab 可完成)、**#8 第一階段**(dFOOOF-SSM 試點若驗證,可在 2026 末提案首個 backbone faithfulness metric 三聯)
**中期修復(2026–2028)**:#1 / #2 / #4 / **#8 第二階段**(需算力但配方明確)
**長期修復(2028+)**:#3 / #6(結構性 + 倡議)

### 為什麼這份稽核是 LEM 領域 2026 的最重要觀察

**原因 1: 把三個 GAP 從「具名缺口」升格為「症狀」**

[[GAP_001]] / [[GAP_002]] / [[GAP_003]] 是 SOTA 綜述提及的最常被引用具名缺口。但**單獨解決它們不夠**——它們是症狀,而非疾病。真正的疾病是「6 條回饋線同時斷裂的領域元缺陷」。如果只追逐 GAP_001 / 002 / 003 而不修復回饋線本身,即使解決完三個 GAP,新的具名 GAP 仍會在斷裂的回饋線上不斷生成。

**原因 2: 解釋為什麼 LEM 領域進入「擴展期 vs 校準期」失衡**

LEM 在 2024 年範式分化、2025 年大規模 scaling、2026 年部署前沿——**短時間內走完 LLM 從 2017 到 2022 的路**。但 LLM 走 5 年是因為**期間有 Chinchilla / scaling laws / lm-evaluation-harness 等校準研究反覆訂正**;LEM 沒這個校準階段,使每個範式都「成立後就快速擴展、不回頭驗證」。回饋線斷裂正是這個失衡的具體機制描述。

**原因 3: 提供具體的「先做什麼」優先順序**

修復路徑的優先順序給出**社群可協作的研究投資指南**:

- **2026 第一波**:推動透明度(#7)+ 標準切分(Brain4FMs)+ FLOP 報告倡議
- **2026–2027 第二波**:完成 GAP_002 SingLEM 複製(#5)+ GAP_003 head-to-head(#4 副生)
- **2027–2028 第三波**:GAP_001 scaling law(#1)+ EEG-RLVR(#3)
- **2028+ 第四波**:iEEG 公開語料倡議(#6)+ EEG-BIDS 擴展

對 `LargeEEGModel_UnifiedArch/` 的研究投資意涵:不能只追逐個別 GAP,要同時投資**回饋線基礎設施**(基準、ablation、開源、跨 lab 協作)。

---

## 7. 解決真實問題

### 7a. 純 EEG 領域內應用

- **臨床**:癲癇偵測 / 睡眠分期 / 異常 EEG 篩檢 / 阿茲海默早期診斷
- **BCI**:運動想像 / P300 拼字 / SSVEP / 工作負荷監測
- **Affective Computing**:情緒識別(SEED / FACED)/ 注意力監測

這些是 LEM 文獻的傳統靶心,五範式都聚焦於此。

### 7b. 跨域應用 — **這是這個 repo `LargeEEGModel_UnifiedArch` 真正的命題**

LEM 不是被搬出去解決別人的問題(像 LLM 把 latticework 帶到各領域),而是**作為接收端**——把 LLM / LSM / LVM 已成熟的模組系統地搬進來填空白格。**「體的最強形態」的逆向版本:借鑑映射而非輸出借鑑**。

#### 7b.1 為什麼需要這份跨域配方移植表

`10_Research/` 底下有四份 SOTA(LLM / LSM / LVM / LEM)。LEM session 的觀察是:**EEG 領域的所有主要設計幾乎都是從鄰近領域借鑑而來**——但目前的借鑑是**零散的、單篇論文的、隱性的**:

- [[P114_BENDR|BENDR]] 借 wav2vec 2.0 但 2021 年的論文沒明寫「我借自 LSM」
- [[P135_LaBraM|LaBraM]] 借 BEiT 但論文重點在 EEG 細節而非跨域同構
- [[P147_REVE|REVE]] 用 LLaMA 架構 + NeRF Fourier features 但沒明寫「我借自 LLM + LVM」
- [[P144_NeuroLM|NeuroLM]] 借 AudioPaLM + GPT-2 但讀者不會自然連到 LSM

系統化的「跨域配方移植表」是這個 repo 真正應該產出的東西——不是再寫一篇 LEM 論文,而是讓 LEM 的後繼研究者**不再重新發明輪子**。

#### 7b.2 主表:LEM 缺口 ↔ 鄰近領域成熟模組

| # | LEM 缺口(目標) | 鄰近領域成熟模組(來源) | 移植可行性 | 試點任務 | 預期難點 | 對應 GAP |
|---|----------------|---------------------|-----------|---------|---------|----------|
| 1 | 無 [[LEM Scaling Law]] | LLM [[Chinchilla Scaling Law]] (Hoffmann 2022) / LVM [[P42_DINOv3\|DINOv3]] / [[P33_AIMv2\|AIMv2]] scaling | **直接移植**:套 IsoFLOP 設計 + 至少 2D(data × params)掃描 | 在 [[P152_TUEG\|TUEG]] 子集上做 ≥3 資料 × ≥3 參數 = 9 個 pretraining run,擬合 IsoFLOP 曲線 | GPU 算力(≥6 個月 8× A100 cluster);需 ≥100k h 開源 EEG 仍稀缺 | **GAP_001** |
| 2 | 五範式內部假設「pretrain → frozen / linear-probe → done」 | LLM SFT → DPO → RLVR 多階段後訓練;OpenAI / Anthropic / DeepSeek 全部走多階段 | **需改造**:EEG 缺可驗證獎勵,但 subject-level 對齊損失 / 醫師偏好標註可作類似機制 | 在 [[P144_NeuroLM\|NeuroLM]] 後加 SFT(已有)+ DPO(用配對醫師判讀)+ RLVR(用 sleep / seizure 可驗證下游) | 醫師偏好標註成本高;EEG 的 CoT 對人類意義不清 | 體 Module E 擴展 |
| 3 | Theme 4 EEG↔text 對齊弱 | LSM [[P80_AudioPaLM\|AudioPaLM]] (text vocab 合併) ≅ 視覺 [[LLaVA]] (visual token 注入 LLM) | **可借鑑**:把 LSM 的「semantic + acoustic 雙 token 流」改造為 EEG「semantic + spectral 雙 token 流」 | 用 [[P116_BIOT\|BIOT]] SSL 編碼器產 semantic token、[[Neural Tokenizer (VQ)]] 對 DFT 頻譜編碼產 spectral token、LM 階層生成 | EEG 的「語義」概念尚不清楚(不像語音有清晰的「內容 vs 音色」二分) | NeuroLM 後繼方向 |
| 4 | 通道彈性多解但無共識 | LVM 的 register tokens / patch-token 統一(DINOv3 等) | **可借鑑**:把 register token 思路套到通道嵌入 | 在 [[Channel-as-Sentence Tokenization]] 之上加 K 個全局 register tokens(類似 ViT [CLS]),提供穩定 anchor | 需消融驗證 register tokens 是否真的提供額外能力 | Plane D 橋接 |
| 5 | 高 inter-subject variance 無系統解 | LSM speaker adaptation(i-vector / xvector / speaker fine-tune)/ LVM test-time training | **正在借鑑**([[P145_NeuroTTT\|NeuroTTT]] / [[P146_PRISM\|PRISM]])但需系統化 | 預訓練加 subject-conditional adapter、微調學受試者 adapter、推論做 test-time 適應 | EEG 的「subject」變異性比語音的「speaker」變異性更大 | 體回饋線新生 |
| 6 | iEEG 無 [[P152_TUEG\|TUEG]] 等價語料 | LSM XEUS 4057 語言多源整合策略 / LVM OpenAerialMap 多源衛星整合 | **可借鑑收案策略,但資料本身需臨床合作** | 多醫院合作收案、IEEG-BIDS 標準、統一去識別、公開釋出 | **結構性缺口**,不是演算法問題;5 年期工作 | 領域結構性缺陷 |
| 7 | Theme 4 缺 RLVR 對應 | LLM RLVR 在數學/代碼可驗證任務先突破(OpenAI o1 / DeepSeek R1) | **可移植**:EEG 的 sleep staging 與 seizure detection 是相對「可驗證」的下游 | 在 [[P144_NeuroLM\|NeuroLM]] AR backbone 上加 RLVR 階段,讓模型先做 CoT(「先判斷頻譜 → 再給 stage」) | EEG 的 CoT 是否有 interpretable 推理鏈 | 體 Module E 擴展 |
| 8 | 領域進入「擴展期 vs 校準期」失衡 | LLM lm-evaluation-harness / Chatbot Arena / LiveBench 三聯評估 | **直接借鑑**:[[P118_Brain4FMs\|Brain4FMs]] 是好開頭,但需擴展為類似的「靜態 + 動態 + 對抗」三聯 | 靜態(Brain4FMs 已有)+ 動態(臨床醫師盲評)+ 對抗(持續更新避免 contamination) | 臨床醫師時間稀缺,動態評估成本高 | 體 Module F 擴展 |
| 9 | 灰盒 EEG backbone 缺**生物物理 anchor**(v1.10 新加) | **神經科學的 [[P164_FOOOF\|FOOOF]]** (Donoghue Nat Neurosci 2020) 把功率譜拆 1/fᵡ + Lorentzian peaks → 直接對應 SSM 的 A 矩陣特徵值結構(實部 = 非週期 exponent χ、共軛複數對 = 共振峰 CF/BW) | **直接移植**:把 FOOOF 在頻域的拆解搬到 [[P157_Mamba\|Mamba]] 的時域複數 A 矩陣;由拉普拉斯變換對偶嚴格保證對應(參見 [[A09_FOOOF_to_SSM_Mapping]]) | dFOOOF-SSM(May21 設計,[[_LAB]] 草地):Block-Diagonal A + Factorized B + Physiologically-Anchored Δ;在 SEED-V / FACED / TUEG 子集驗證 A 矩陣特徵值與傳統 FOOOF 拟合的 R² 對應度 | EEG 非穩態 vs FOOOF 靜態拟合的對應只在「該瞬時等價」意義下成立;雜訊敏感度;高斯 vs 洛倫茲 peak 差異 | 體 Module G 新生 + 回饋線 #8 修復方向 |

#### 7b.3 四份子映射(待完成)

主表是綜合映射的雛形(8 行)。完整版本還需四份子映射,每份應包含**該來源領域的所有相關旗艦**:

**子映射 1: LLM → LEM**(來源:`10_Research/20260501_llm-pretraining-sota/`)
- Chinchilla scaling law → [[GAP_001]] LEM scaling law
- RLVR / GRPO → EEG-RLVR(在 sleep staging / seizure 上試點)
- MoE(DeepSeek-V3 fine-grained MoE + shared expert)→ EEG-MoE(處理多任務 / 多 montage 的特化)
- Long context(YaRN / RoPE extension)→ EEG long-context(超長睡眠 EEG 連續 8 小時建模)
- 多階段後訓練(預訓練 → SFT → DPO → RLVR)→ EEG 多階段後訓練
- KV cache 壓縮(GQA / MLA / MQA)→ EEG attention 壓縮(處理長 sequence)
- FP8 訓練 → EEG FP8 訓練(降低 GPU 成本)

**子映射 2: LSM → LEM**(來源:`10_Research/20260501_lsm-pretraining-sota/`)
- AudioLM 雙 token 流(semantic + acoustic) → EEG 雙 token 流(semantic + spectral)
- AudioPaLM 詞表合併 → [[P144_NeuroLM|NeuroLM]] 已實作,但對齊深度可進一步
- X-Codec(SSL 語意注入 codec) → EEG codec 中注入 SSL 特徵
- Codec2Vec(反向使用:codec → SSL 目標) → EEG VQ token 反向當 SSL 目標
- CALM(連續 audio VAE) → 連續 EEG VAE,挑戰離散 codebook 預設
- Speaker adaptation → Subject adaptation
- Multi-resolution HuBERT → Multi-resolution LEM(多時間尺度同時預訓練)
- ProgRE(progressive residual extraction) → EEG 多目標互補訊號擷取
- XEUS 4057 語言 → EEG 多 site / 多人口的多源整合策略
- SUPERB → [[P118_Brain4FMs|Brain4FMs]] 級基準的設計參考

**子映射 3: LVM → LEM**(來源:`10_Research/20260501_lvm-pretraining-sota/`)
- 視覺 [[P137_MAE|MAE]](He et al. 2022)→ [[P123_CBraMod|CBraMod]] / [[P147_REVE|REVE]] raw-MAE on EEG(已部分實現)
- [[P115_BEiT|BEiT]] 兩階段 VQ → [[P135_LaBraM|LaBraM]] 兩階段 VQ(已實現)
- DINO / DINOv2 / DINOv3 self-distillation → EEG self-distillation(尚未系統實作)
- iBOT(對比 + masked 混合) → [[P126_CoMET|CoMET]] EEG 對比+遮罩混合(已部分實現)
- V-JEPA / I-JEPA(joint-embedding predictive) → EEG-JEPA(預測 latent 而非 raw signal)
- Register tokens → EEG register tokens(主表 #4)
- 視覺 ViT patch + position embedding → [[Channel-as-Sentence Tokenization]](已實現)
- NeRF Fourier features → [[4D Physical Positional Encoding]](已實現)
- 視覺 scaling laws(DINOv3 / AIMv2) → LEM scaling laws(主表 #1)
- 視覺 LLaVA visual token 注入 LLM → [[P144_NeuroLM|NeuroLM]] EEG token 注入 LLM(已實現)

**子映射 4: 綜合 → LEM**(把同一個 LEM 缺口由多個來源領域共同支援)
- **缺口**:LEM 高 inter-subject variance 無系統解
  - LSM 提供:speaker adaptation / i-vector / 多語者 LM
  - LVM 提供:test-time training / domain generalization
  - LLM 提供:LoRA / adapter / prompt-tuning 輕量化技術
  - 綜合配方:預訓練加 subject-conditional adapter(借自 LSM)+ 微調 LoRA(借自 LLM)+ 推論做 test-time training(借自 LVM)
- **缺口**:[[GAP_001]] LEM Scaling Law
  - LLM 提供:Chinchilla IsoFLOP 設計
  - LVM 提供:DINOv3 / AIMv2 視覺 SSL 的 scaling 結論
  - LSM 提供:XEUS 4057 語言的「資料多樣性 vs 規模」教訓
  - 綜合配方:IsoFLOP(LLM 來)+ 資料多樣性軸(LSM 來)+ 視覺 SSL 經驗的 plateau 範圍(LVM 來)
- **缺口**:LEM 灰盒 backbone 設計(**v1.10 新加,Module G 新生**)
  - **神經科學提供**:[[P164_FOOOF|FOOOF]](Donoghue 2020 Nat Neurosci)頻域 1/fᵡ + Lorentzian peak 拆解;E/I 平衡的 χ 代理變數
  - **LLM 提供**:SSM 系譜整套([[P156_HiPPO|HiPPO]] → [[P155_S4|S4]] → [[P157_Mamba|Mamba]] → [[P158_Mamba_2|Mamba-2]])+ hybrid 架構配方([[P171_Jamba|Jamba]] attention:Mamba = 1:7 + MoE)
  - **LSM 提供**:CLIP-style 對比學習對齊跨個體([[P167_CEBRA|CEBRA]] 將之搬到 neural data)+ pattern alignment 對齊轉移規則([[P162_State_Mamba|State Mamba]] 創始)
  - **LVM 提供**:解耦設計範式(ViT spatial vs temporal attention)→ [[P163b_STHMA|STHMA]] Decoupled Spatial-Temporal Scan;dual-domain physics-aware embedding(類似 NeRF Fourier features)
  - **解釋性提供**:Plan A intrinsic([[P165_CBM|CBM]] / [[P169_NAM|NAM]] / [[P172_NoBottleneckCBM|MCBM]] / [[P173_IB_CBM|IB-CBM]])+ Plan B post-hoc([[P166_TCAV|TCAV]] / [[P170_MambaLRP|MambaLRP]])
  - 綜合配方 = **dFOOOF-SSM 自家設計**(May21,[[_LAB]] 草地):Mamba-3 複數 A 矩陣 + 強制 Block-Diagonal(`A_aperiodic`/`A_periodic` 分塊對應 FOOOF 拆解) + IB-CBM entropy surrogate 防 concept leakage + 訓完後用 MambaLRP 跑歸因 + TCAV 驗證概念敏感度
  - 證據基礎見 [[A09_FOOOF_to_SSM_Mapping]](拉普拉斯對偶數學保證) + [[D15_LEM_Whitebox_vs_Greybox_vs_Blackbox_SSM]](三方對立的位置感) + [[E12_LEM_Interpretability_Plan_A_vs_B]](雙派並用策略)

#### 7b.4 子映射每行的 5 欄格式

子映射的每行應遵循 5 欄格式:

| 欄位 | 說明 |
|------|------|
| **來源論文** | 來源領域的具體論文 + 引用 key |
| **目標 LEM 缺口** | 對應的 LEM 缺口(明確化、可量化) |
| **移植配方** | 具體可實作的步驟(不是「考慮借鑑」這種模糊說法) |
| **預期難點** | 移植中可能失敗的點(EEG vs 來源領域的本質差異) |
| **試點任務** | 第一個可驗證的小規模實驗 |

主表已給出 8 行的雛形;子映射 1–4 在後續工作中擴充到 30+ 行(每子映射 ~7–10 行)。

#### 7b.5 跨域映射的四條元規則

**規則 1: 不對稱依賴**

LEM 從 LLM / LSM / LVM **大量借入**,但**幾乎沒有反向輸出**(只有 [[P116_BIOT|BIOT]] 的多生理對齊概念、4D 物理 PE 對 LSM/LVM 偶有啟發)。**這個不對稱是 LEM 領域目前的位置**——還在「青年期」,主要任務是吸收成熟領域的模組。

**規則 2: 借鑑層次**

借鑑可分三個層次,從淺到深:
- **L1 直接抄寫**:把 LLM 的 GPT-2 backbone 直接接 EEG token([[P144_NeuroLM|NeuroLM]] 風)— 容易但對齊深度可疑
- **L2 概念對應**:把 LSM 的「雙 token 流」改造為 EEG 的「semantic + spectral」(主表 #3) — 中等難度,需要創造性翻譯
- **L3 元方法論借鑑**:把 LLM 的「scaling law 文化」(IsoFLOP + 模型大小 ablation 組合)整套搬來(主表 #1) — 困難但價值最高

主表 8 行中,大部分是 L2 / L3,而非 L1——**真正有價值的借鑑都需要創造性翻譯,不是直接抄**。

**規則 3: 結構性缺口無法靠借鑑解**

LEM 的 iEEG 公開語料缺席、電極座標元資料缺乏、跨醫院通道命名混亂——**這些是結構性缺口**,不靠借鑑能解,需要倡議與基礎設施工作(主表 #6)。混淆這兩類會導致錯誤的研究投資。

**規則 4: EEG 特化必須保留的部分**

並非所有 LEM 設計都應該「越像 LLM 越好」。EEG 的高 inter-subject variance、subject / device / site shift、低 SNR、非穩態——這些是 EEG 的本質特性,**必須保留領域特化**:

- **可借鑑層**:Plane B(分詞器架構)、Plane C(SSL 範式)、部分 Plane E(後訓練多階段)
- **領域特化層**:Plane D(通道彈性,EEG 原創)、Plane E 的 subject adaptation(EEG 變異性遠大於語音)、Plane F 的臨床評估(醫師標準)
- **結構限制層**:Plane A 的 iEEG 缺資料(無法靠演算法解)

#### 7b.6 為什麼這份表是 repo 的核心金礦

1. **使 LEM 的後繼研究不再重新發明輪子**:看完這份表,新 LEM 計畫不必從零摸索「該借誰的什麼配方」
2. **使 `LargeEEGModel_UnifiedArch` 的「unified」名實相符**:四份 SOTA 不是並列,而是有 LLM/LSM/LVM → LEM 的方向性整合
3. **使 LEM 的 GAP_001/2/3 變成可動工的清單**:每個 GAP 都有對應的「跨域可借配方」,而非空泛的「未來研究」
4. **使這個 repo 對外有獨特貢獻**:純 LEM 領域 SOTA 已有 5 份綜述(2025–2026 EEG-FM 綜述);**獨特貢獻是「跨域映射」這個沒人做過的角度**

### 7c. 對 `LargeEEGModel_UnifiedArch/` 整體的意義

`10_Research/` 底下有四份 SOTA(LLM / LSM / LVM / LEM),其中 LEM 是接收端,前三份是來源端。**整個 repo 的真正交付物不是這四份 SOTA,而是「四份 SOTA 之間的映射表」**。完整版本還需:

- 一份 LLM→LEM 映射(scaling laws、RLVR、MoE、long context、多階段後訓練)
- 一份 LSM→LEM 映射(雙 token 流、語者/受試者適應、多 codec 殘差)
- 一份 LVM→LEM 映射(MAE 高遮罩比、JEPA、register tokens、scale-aware PE)
- 一份**綜合**映射,把同一個 LEM 缺口由多個來源領域共同支援

這四份映射 = `LargeEEGModel_UnifiedArch/` 的「unified architecture」真正的內涵。

[[40-Body/cross_domain_import_table]] 是綜合映射的雛形(8 行),四份子映射尚待完成。

---

## 8. 系統的演化動向

基於 [[20-Lines/Evolution-LEM_Pretraining_Paradigms]] 的時間軸與本檔 §6 的回饋稽核,LEM 體 2026–2028 的預期演化:

### 第一波(2026,可由社群推動)
- 推動 [[P118_Brain4FMs|Brain4FMs]] 級標準切分 → 修復回饋 #1 / #5
- 倡議 FLOP 報告(可仿 LLM 領域 model card 標準) → 為回饋 #1–3 建立座標軸
- 開源 ablation 結果(包括失敗案例) → 修復回饋 #4 的隱性

### 第二波(2026–2028,需投入算力)
- 完成 [[GAP_001]] 三維 scaling 掃描 → 修復回饋 #1 / #2
- 完成 [[GAP_002]] SingLEM 複製 → 修復回饋 #5
- 完成 [[GAP_003]] VQ vs raw-MAE head-to-head → 修復回饋 #4
- 出現首篇 EEG-RLVR 嘗試(借自 LLM 配方)
- 出現「VQ + 4D 物理 PE」格子的填補論文(分類學空白)

### 第三波(2028+,需基礎設施)
- 推動 iEEG 公開語料倡議 → 修復回饋 #6 結構性層面
- 建立 EEG-RLVR / 部署現場 → 預訓練回饋(類似 LLM RLHF)→ 修復回饋 #3
- 標準化電極座標元資料(BIDS-EEG 擴展) → 為 [[4D Physical Positional Encoding]] 等 setup-agnostic 路線提供基礎設施
- LEM 級 LiveBench / Chatbot Arena 出現 → Plane F 真正啟動 3D 性質

---

## 9. 整體圖

```
                            ┌──────────── 跨域借鑑 ───────────┐
                            │                                  │
                  LLM Chinchilla / SFT-DPO-RLVR / MoE          │
                  LSM AudioPaLM / speaker adaptation           │
                  LVM MAE / BEiT / register tokens             │
                            │                                  │
                            ↓                                  │
   ┌────────────────────────────────────────────────────────┐  │
   │                                                        │  │
   │                       LEM Body                          │  │
   │                                                        │  │
   │  [A: 資料]──→[B: tokenizer (可選)]──→[C: 預訓練目標]    │  │
   │  TUEG +      LaBraM K=8192      Theme 1/2/3/4        │  │
   │  92 datasets DFT 振幅+相位        BENDR/CBraMod/       │  │
   │              (Theme 3/4 用)       LaBraM/NeuroLM/REVE  │  │
   │                                                        │  │
   │       ↓                  ↓                  ↓          │  │
   │                                                        │  │
   │                   [D: 通道彈性]                          │  │
   │                   Channel-as-Sentence /                │  │
   │                   4D Physical PE /                     │  │
   │                   Single-channel(SingLEM)              │  │
   │                                                        │  │
   │                          ↓                             │  │
   │                                                        │  │
   │                  [E: 後預訓練 / 部署]                    │  │
   │                  Linear probe / fine-tune /             │  │
   │                  Multi-task instruction (NeuroLM) /    │  │
   │                  Test-time adaptation (NeuroTTT/PRISM) │  │
   │                                                        │  │
   │                          ↓                             │  │
   │                                                        │  │
   │                  [F: 評估與基準]                         │  │
   │                  Standard Downstream Suite /            │  │
   │                  Brain4FMs(2026)/                     │  │
   │                  缺 FLOP 報告 → GAP_001 無法解          │  │
   │                                                        │  │
   │                                                        │  │
   │  回饋線(7→1 通,6 條斷裂)— 領域元缺陷                   │  │
   │                                                        │  │
   └────────────────────────────────────────────────────────┘  │
                                                                │
                            ↓                                   │
                                                                │
                         下游應用                                │
                  純 EEG: 臨床 / BCI / 情緒                       │
                  跨域: LEM 作為 LLM/LSM/LVM 的接收端 ────────────┘
```

---

## 索引

- **點(32+)**:`10-Literature/` 12 個完整 6 欄位 + 20+ 名詞清單(在 [[notes/knowledge_system]] 上層 §點節)
- **線(7)**:`20-Lines/`
  - [[20-Lines/Evolution-LEM_Pretraining_Paradigms]]
  - [[20-Lines/Hierarchy-Five_Paradigms_Taxonomy]]
  - [[20-Lines/Debate-VQ_vs_RawMAE]]
  - [[20-Lines/Debate-Single_vs_Multichannel]]
  - [[20-Lines/Debate-Scale_vs_Architecture]]
  - [[20-Lines/Dependency-LEM_Prerequisite_Chain]]
  - [[20-Lines/Analogy-Cross_Domain_Import]]
  - [[20-Lines/Loop-Eval_Pretraining_Feedback_Failure]]
- **面(6)**:`30-Planes/`
  - [[30-Planes/Plane_A-Pretraining_Data_Engineering]]
  - [[30-Planes/Plane_B-Neural_Tokenizer]]
  - [[30-Planes/Plane_C-Pretraining_Objective]]
  - [[30-Planes/Plane_D-Channel_Flexibility]]
  - [[30-Planes/Plane_E-Post_Pretraining_Deployment]]
  - [[30-Planes/Plane_F-Evaluation_Benchmarking]]
- **體(本檔 + 2 個附屬)**:`40-Body/`
  - **lem_system.md**(本檔)
  - [[40-Body/cross_domain_import_table]]
  - [[40-Body/feedback_loop_audit]]

---

**版本**:v0.1(2026-05-02 / 2026-05-03 完成首次完整重構)
**承接**:`step6_sota_review.md` + `step7_gap_analysis.md`
**下游**:預期接到 `Algorithm/` 下的具體實作,以及 `LargeEEGModel_UnifiedArch/` 的「unified architecture」整合產出
