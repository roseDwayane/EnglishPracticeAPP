---
schema_version: "1.0"
id: F01_Architecture
type: plane
name: "Plane F01: Architecture"
description: "神經網路結構模組——transformer + 配套元件 + MoE 變體 + attention 效率改進的整合面"

# === 三層 Tag ===
asjc: [1702, 1706, 1707]
asjc_label: [AI, CS-Apps, Computer-Vision]
cpc: [G06N3/02, G06N3/04]
cpc_label: [neural-networks, architecture]
tags: [LLM, architecture, MoE, attention]

# === 領域 / 主題 ===
domain: [AI]
field: [NLP, LLM, LVM]

# === 生命週期 ===
status: stable
created: 2026-05-01
updated: 2026-05-04

# === Plane 專屬 ===
member_points: [P01_Transformer, P02_BERT, P03_RoPE, P04_RMSNorm, P05_SwiGLU, P06_GQA, P07_MLA, P08_FlashAttention, P09_MoE, P10_Switch_Transformer, P11_Mixtral, P12_DeepSeekMoE]
adjacent_planes: [F02_Scaling_Theory, F03_Data_Engineering, F04_Training_Methodology]

# === 跨層連結 ===
related_lines: [D01_Dense_vs_MoE, E01_MoE_Lineage, E04_Position_LongContext_Lineage]
related_body: [B01_LLM_Training_System]
---

# Plane F01: Architecture(架構模組)

> **面定位**:給定 token 序列輸入,如何設計神經網路使其在規模化下穩定、高效、可訓練。**這個面是整個 LLM 訓練系統最底層的物理層**——所有後續面的決策都建立在這裡的選擇上。

---

## 1. 解決什麼問題?

**核心問題**:把離散 token 序列(或離散化後的任何模態訊號)映射到連續表徵空間,並使此映射函數能在 N 從 1M 擴展到 1T 參數的規模下:
- 訓練穩定(無 loss spike、收斂可預測)
- 推論可服務化(KV cache 可控、batch friendly)
- 對下游任務 transfer 友善(in-context learning、fine-tune)

**它不負責**:訓練什麼(那是 F04)、資料(F03)、對齊(F05)、能力預測(F02)——只負責「**這台引擎本身的物理設計**」。

**在系統中的角色**:F01 是系統的「**底層硬體**」(雖然是軟體)— 糟糕的架構選擇(如 Post-LN 在 100B+)會讓後續階段都崩潰;良好選擇(如 [[P03_RoPE]] + [[P08_FlashAttention]])使長 context 與大規模訓練變成可能。

---

## 2. 核心概念有哪些?

### 子模組 1:基底架構元件
- [[P01_Transformer]] — multi-head self-attention + FFN 骨架,2017 確立後幾乎不變
- [[P03_RoPE]] — 位置編碼當代預設(取代 sinusoidal / learnable absolute)
- [[P04_RMSNorm]] — 規範化層(取代 LayerNorm,Pre-RMSNorm 配置)
- [[P05_SwiGLU]] — FFN 激活(取代 ReLU/GeLU)

### 子模組 2:Attention 效率
- [[P06_GQA]] — Grouped-Query Attention,KV cache 4× 壓縮
- [[P07_MLA]] — Multi-head Latent Attention,KV 壓到 latent space,-93% 記憶體
- [[P08_FlashAttention]] — IO-aware 精確 attention,2-4× wall-clock 加速

### 子模組 3:MoE 譜系(稀疏激活)
- [[P09_MoE]] / [[P10_Switch_Transformer]] / [[P11_Mixtral]] / [[P12_DeepSeekMoE]]

### 「現代 frontier dense 模型 7 件套」
[[P01_Transformer]] decoder-only + [[P03_RoPE]] + [[P04_RMSNorm]](Pre-)+ [[P05_SwiGLU]] + [[P06_GQA]] + [[P08_FlashAttention]] + RoPE 長度擴展。**2023 後幾乎所有開源 frontier dense 模型(Llama 2/3、Mistral、Qwen、Phi、Gemma)的共通配方**。

---

## 3. 概念之間的關係

### 演化線
- 架構家族:[[P01_Transformer]](2017,encoder-decoder)→ 三分裂(BERT encoder-only / GPT decoder-only / T5 encoder-decoder)→ 2022 後 decoder-only 收斂為通用主流
- MoE 譜系:見 [[E01_MoE_Lineage]]
- 位置編碼譜系:見 [[E04_Position_LongContext_Lineage]]

### 對立線
- [[D01_Dense_vs_MoE]] — Llama 3 405B dense vs DeepSeek-V3 671B/37B MoE(2026 仍未收斂)

### 因果線
- Post-LN 在 100B+ 訓練易 loss spike → [[P04_RMSNorm]] + Pre-RMSNorm 成標配
- [[P02_BERT]] 在 ~1B plateau → decoder-only 接管通用模型
- 長 context 需求 → standard attention N² HBM 瓶頸 → [[P08_FlashAttention]] 解開

---

## 4. 常用方法

1. **Decoder-only autoregressive**(對應 [[P01_Transformer]]):2022 後通用模型主流
2. **Pre-RMSNorm + RoPE + GQA + SwiGLU 7 件套**:dense 模型穩定訓練配方
3. **MoE 稀疏激活**(對應 [[P09_MoE]]):總參數可達 1T 而激活只佔 5-10%
4. **FlashAttention**(對應 [[P08_FlashAttention]]):長 context + 大 batch 訓練必備
5. **MLA**(對應 [[P07_MLA]]):進一步壓縮 KV cache,DeepSeek-V3 採用

---

## 5. 常見錯誤

1. **Post-LN 在 frontier scale**:>10B 後 loss spike 機率高,要用 Pre-LN/RMSNorm。對應 [[D01_Dense_vs_MoE]] 中的 stability 子議題
2. **MoE 粗粒度+無 shared expert**:Mixtral-style 2024 後已被 [[P12_DeepSeekMoE]] 細粒度+shared 取代
3. **忽略 KV cache 壓縮**:長 context 推論時 GQA/MLA 是必須,不是可選
4. **位置編碼用 learnable absolute**:外推差,等於放棄長度擴展能力——應該用 [[P03_RoPE]]

---

## 7. 與其他 Plane 的關係

- **下游依賴本面**:F03 Data、F04 Training、F05 Post-Training 全部建立在 F01 架構選擇之上
- **被 F02 規劃**:[[F02_Scaling_Theory]] 的 N (參數量) 推薦回頭決定 F01 架構大小
- **回饋自 F06**:[[F06_Evaluation]] 的結果可能逼回頭改 F01(如 long-context eval → 推 RoPE extension)

---

<!--
這是一張 example Plane 卡(從 LLM KB 改寫,frontmatter 已對齊新 canonical schema)。
完整原始版本見:10_Research/20260501_llm-pretraining-sota/notes/knowledge_system/30-Planes/F01_Architecture.md
-->
