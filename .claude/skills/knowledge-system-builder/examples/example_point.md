---
schema_version: "1.0"
id: P03_RoPE
type: point
name: "Rotary Position Embedding (RoPE)"
description: "透過旋轉 Q/K 向量的角度自動編碼相對位置,後續長 context 擴展(YaRN/ABF)的共同基底"

# === 三層 Tag ===
asjc: [1702, 1706]
asjc_label: [AI, CS-Apps]
cpc: [G06N3/02]
cpc_label: [neural-networks]
tags: [LLM, position-encoding, attention, foundation-model]

# === 領域 / 主題 ===
domain: [AI]
field: [NLP, LLM]

# === 生命週期 ===
status: stable
created: 2021-04-20
updated: 2026-05-04

# === 短句型關係(雙邊事實) ===
parent: P01_Transformer
parts: []
depends_on: [P01_Transformer]
caused_by: []
causes: [P22_YaRN]

# === 跨層連結 ===
related_lines: [E04_Position_LongContext_Lineage, A02_MLM_Cross-Modal_Pattern]
related_planes: [F01_Architecture]
related_body: [B01_LLM_Training_System]

# === Point 專屬 ===
source: SuEtAl2021
year: 2021
claim_type: methodological
---

# Rotary Position Embedding (RoPE)

> **核心主張**:不在 token embedding 上加位置向量,改為對 Q/K 各個 head 在複數平面上「按位置旋轉」,使 attention 內積天然編碼相對位置;此設計同時支持外推與長度擴展(YaRN/ABF/PoSE),成為 2023 後幾乎所有前沿 LLM 的位置編碼預設。

## 來源
- 作者:Su et al.(追一科技)
- 年份:2021(Neurocomputing 2024 正式版)
- 出處:"RoFormer: Enhanced Transformer with Rotary Position Embedding"
- citation key: `SuEtAl2021`
- 連結:arXiv:2104.09864

## 目的
傳統位置編碼有三個問題:(1) sinusoidal absolute(原 Transformer)無法良好外推到訓練未見的長度;(2) learnable absolute(BERT、GPT-2)同樣外推差且消耗參數;(3) relative position bias(T5、ALiBi)需額外加項,與 attention 計算耦合。RoPE 想用單一機制同時提供「相對位置敏感」與「易於長度外推」。

## 核心主張(展開)
把每個 attention head 的 Q、K 視為偶數維複數向量,對位置 m 的 token 將其 Q、K 旋轉 mθ 角(不同維度用不同 θ)。當算 q_m · k_n 內積時,旋轉差 (m-n)θ 自然出現——attention score 因此只依賴「相對位置 m-n」而非絕對位置。此外因旋轉是線性可逆的算子,可後續用 NTK-aware scaling、YaRN、ABF 等方法重縮放 θ 以擴展訓練未見的長度。

## 方法
- 對每個 attention head 的 Q、K(d_head 偶數),把相鄰兩維視為複數平面上的點 (x, y) → x + iy
- 對位置 m 的 token,把該複數乘以 e^(imθ_i) 旋轉 mθ_i 角(θ_i = 10000^(-2i/d_head))
- 實作上:用 cos/sin lookup table + element-wise 乘法,避免顯式複數運算
- V 不旋轉(只 Q/K)
- Pre-attention 應用,對 attention pattern 透明

## 發現
- 在 GLUE / 語言建模上略勝 sinusoidal 與 learnable absolute
- 真正的價值在**後續長度擴展**:同一份 RoPE 預訓練模型,套上 NTK-aware scaling / YaRN / PoSE 即可從 2K 擴到 128K 甚至 1M context,僅需少量長文本微調
- 2023 後採用情況:LLaMA、Mistral、Falcon、Qwen、DeepSeek、Gemma、Phi 全部採用 RoPE;Llama 3 在 128K 用 ABF 變體
- 缺點:在極端長度下 high-frequency 維度旋轉太快會混疊,因此衍生 YaRN(只重縮放 low-frequency 維度)等修正

## 啟發
- **被啟發**:[[P01_Transformer]] 的 sinusoidal positional encoding、Shaw et al. 2018 relative position(把相對距離塞進 attention bias 的早期嘗試)
- **啟發了**:[[P22_YaRN]](RoPE 的 long-context scaling 修正)、Llama 3 的 ABF(angular base frequency 變體)、所有 2023 後前沿 LLM 的位置編碼選擇

---

<!--
這是一張 example Point 卡(從 LLM KB 改寫,frontmatter 已對齊新 canonical schema)。
完整原始版本見:10_Research/20260501_llm-pretraining-sota/notes/knowledge_system/10-Points/P03_RoPE.md
-->
