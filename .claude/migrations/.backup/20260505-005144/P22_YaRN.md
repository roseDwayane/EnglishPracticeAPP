---
schema_version: "0.9"
id: P22_YaRN
type: point
name: YaRN (Yet another RoPE extensioN)
description: NTK-aware RoPE 頻率重縮放 + ramp 函數,長度擴展(8K→128K→1M)的標準路徑
asjc: [1702, 1706]
asjc_label: [AI, CS-Apps]
cpc: [G06N3/08, G06N3/084]
cpc_label: [learning-methods, backprop]
tags: [LLM, foundation-model, position-encoding, long-context]
domain: [AI]
field: [NLP, LLM]
status: stable
created: 2026-05-05
updated: 2026-05-05
parent:
parts: []
depends_on: [P01_Transformer, P03_RoPE, P21_Multi-Stage_Training_Pipeline]
caused_by: [P03_RoPE]
causes: []
related_lines: []
related_planes: [F04_Training_Methodology]
related_body: [B01_LLM_Training_System]
source: PengEtAl2023YaRN
year: 2023
claim_type: methodological
---

# YaRN (Yet another RoPE extensioN)

> **核心主張**:當把 [[P03_RoPE]] 預訓練模型(典型 context 8K-32K)外推到更長 context(128K-1M)時,直接外推會在 high-frequency 維度產生混疊;YaRN 對 RoPE 的不同頻率維度套用「**分頻率帶的 ramp 重縮放**」(low-frequency 大幅 stretch、high-frequency 不動、中間 ramp 過渡),配合少量長文本微調(~1B tokens)即可乾淨擴展到原訓練長度的 16-32×;**YaRN 是 2023 後幾乎所有 frontier LLM 長 context 擴展的標準路徑**。

## 來源
- 作者: Peng, Quesnelle, Fan, Shippole(Nous Research / EleutherAI)
- 年份: 2023
- 出處: arXiv 2309.00071, "YaRN: Efficient Context Window Extension of Large Language Models"
- citation key: `PengEtAl2023YaRN`(在 SOTA review 以 YaRN 形式被多個 frontier TR 引用)
- 在本 SOTA review 位置: T4 架構創新(共識:RoPE 擴展三件套之一,與 NTK-aware、ABF 並列)

## 目的
RoPE 預訓練模型在訓練未見的長度上**外推極差**(perplexity 暴漲)。早期方案:(1) Position Interpolation(PI,Chen 2023)直接把位置壓縮 → 高頻維度語義丟失;(2) NTK-aware scaling(2023 social media)只重縮放 base θ → 對 low-frequency 不夠激進;(3) 簡單 ABF(Adjusted Base Frequency)損失 fine-grained 位置敏感。YaRN 想結合這些方法的優點,**對不同頻率維度差別處理**:high-frequency 保留(維持 fine-grained 位置)、low-frequency 大幅 stretch(吸收長距離擴展)、中間 ramp 平滑過渡。

## 核心主張(展開)

YaRN 的關鍵 insight:RoPE 不同維度有不同的旋轉頻率(θ_i = base^(-2i/d)),對應「波長」從幾個 token 到上萬 token 不等。**短波長維度(high-frequency)**已在預訓練中見過完整旋轉週期,不需 stretch;**長波長維度(low-frequency)**對應遠超預訓練長度的位置,需 stretch 才能涵蓋擴展後的範圍。具體:

- 對 wavelength λ_i < 預訓練長度 L 的維度:不變(高頻)
- 對 wavelength λ_i > L · scale 的維度:Position Interpolation 式 stretch(低頻)
- 之間用 ramp 函數平滑過渡

加上**「attention scaling factor」**(對 attention logits 額外乘 √(1/log(scale)) 修正 entropy 變化)。整體配合 ~1B tokens 長文本微調,可把 Llama 2(4K)擴到 128K context,perplexity 隨長度持平,**比 PI / NTK-only / ABF 都更穩定**。

## 方法

- 輸入:預訓練 context length L、目標 context length L · s(scale factor s,典型 4-32)
- 對每維 i:
  - 計算 wavelength λ_i = 2π / θ_i
  - 若 λ_i < L:不變(完全保留)
  - 若 λ_i > L · s:θ_i' = θ_i / s(完全 PI 式 stretch)
  - 之間:ramp 平滑插值
- Attention scaling:logits 乘 √(1/log(s))
- Fine-tune:在 long-context 文本(書籍、超長文檔、code repos)上 ~0.1-1B tokens 微調
- 推論時直接用新 θ,無額外計算成本

## 發現

- Llama 2 7B + YaRN(s=32):從 4K 擴到 128K,perplexity 在 128K 與 4K 相當
- 在 needle-in-a-haystack 評估中保持 retrieval 準確度
- 比 PI、NTK-aware、ABF 在等量微調 budget 下穩定勝出
- 採用情況:**Llama 3 在 128K 採 ABF 變體(YaRN-style 改良)**、Mistral 7B v0.2、Qwen 2.5 / 3、DeepSeek-V2 / V3、Yi-200K 等多個前沿模型用 YaRN 或其變體達成 100K+ context
- 後續 LongRoPE(Microsoft 2024)在 YaRN 基礎上用搜尋自動找最佳 ramp 函數,擴到 2M context

## 啟發

- **被啟發**:[[P03_RoPE]](必要前置,沒 RoPE 就沒 YaRN)、Position Interpolation(Chen 2023)、NTK-aware scaling(2023 社群提出)、ABF(Adjusted Base Frequency)、long-context attention 的 Streaming-LLM 等思路
- **啟發了**:
  - LongRoPE(Microsoft 2024)、PoSE(Zhu 2023,position skip extension)
  - 整個「RoPE-based long context」研究線的標準化
  - 後續 frontier 模型把「long context」變成標配能力(2K → 128K → 1M 三年內完成)
  - 評估方法演化:needle-in-haystack、RULER、LongBench 等專門 long-context 基準

## 相關

- 屬於:**面 D. Training Methodology**(也屬於面 A 的位置編碼擴展子題)
- 涉及線:
  - 演化線(長 context 擴展):RoPE → PI → NTK-aware → **YaRN** → LongRoPE
  - 依賴線:**YaRN 完全依賴 [[P03_RoPE]]**(對 ALiBi、relative bias 等位置編碼方案不適用)
  - 依賴線:Long-context 擴展是 [[P21_Multi-Stage_Training_Pipeline]] 的「Stage 4」步驟
  - 因果線:YaRN 公開 → 開源 100K+ context 模型可行 → long-context 應用(法律、醫療文檔、長程 code 分析)爆發
- 跨域意義:**對 EEG 而言,「長 context」對應「長時間 EEG 段」(多分鐘 sleep staging、連續 monitoring)。LaBraM 等模型典型只處理 ~30 秒段,若想處理數分鐘以上需類似 YaRN 的擴展。直接遷移可行——RoPE-based EEG transformer + YaRN-style θ 重縮放,然後在長 EEG 段上微調。這是 GAP_002 多階段中「Stage 4 long-context」對應的 EEG 工作**
