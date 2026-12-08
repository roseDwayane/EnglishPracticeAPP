# CPC Common Codes — Cary 領域常用對照

> Cooperative Patent Classification (CPC) leaf-level codes most relevant to AI / ML / EEG / BCI patents.
> CPC 由 USPTO 與 EPO 共同維護,跟 IPC 兼容但更細。
> 使用方式:在卡片 frontmatter 填 `cpc: [G06N3/02, G06N20/00]` + `cpc_label: [neural-net, ml]`。

---

## CPC Section 速查

| Section | 範圍 |
|---|---|
| A | Human Necessities(人類必需品)— 醫療器材在 A61 |
| B | Performing Operations; Transporting |
| C | Chemistry; Metallurgy |
| D | Textiles; Paper |
| E | Fixed Constructions |
| F | Mechanical Engineering; Lighting; Heating; Weapons; Blasting |
| **G** | **Physics(物理)— ML / 計算機系統大宗在這** |
| **H** | **Electricity(電學)— 通信、電路、電子裝置** |
| Y | General Tagging of New Technological Developments |

---

## G06 — Computing; Calculating; Counting(最重要 section)

### G06N — Computing arrangements based on specific computational models

| Code | 內容 | 對應主題 |
|---|---|---|
| G06N3/00 | 基於生物學模型的計算機系統 | 神經形態計算總綱 |
| **G06N3/02** | **Neural networks** | **大宗 — 任何神經網路專利** |
| G06N3/04 | Architecture, e.g., interconnection topology | 架構創新 |
| G06N3/0455 | Auto-encoder networks; Encoder-decoder | Encoder-decoder |
| G06N3/0464 | Convolutional networks(CNN) | CNN |
| G06N3/0475 | Generative networks(GAN) | GAN |
| G06N3/048 | Activation functions | 激活函數 |
| G06N3/049 | Temporal neural networks(spiking, RNN) | RNN / SNN |
| G06N3/0495 | Quantization | 模型量化 |
| G06N3/08 | Learning methods | 學習方法總綱 |
| G06N3/084 | Backpropagation | 反向傳播 |
| G06N3/088 | Non-supervised learning | 自監督 / 無監督 |
| G06N3/092 | Reinforcement learning | RL / RLHF / RLVR |
| G06N3/094 | Adversarial learning | 對抗學習 |
| G06N3/096 | Transfer learning | 遷移學習 |
| G06N3/098 | Federated learning | 聯邦學習 |
| **G06N20/00** | **Machine learning** | **泛 ML(無特定模型)** |
| G06N20/10 | Kernel methods, e.g., SVM | SVM |
| G06N20/20 | Ensemble learning | 集成學習 |
| G06N5/00 | Computer systems using knowledge-based models | 知識系統 / 規則 |

### G06F — Electric digital data processing

| Code | 內容 | 對應主題 |
|---|---|---|
| G06F40/00 | Handling natural language data | NLP 總綱 |
| G06F40/30 | Semantic analysis | 語意分析 |
| G06F40/40 | Processing or translation of natural language | NLP / MT |
| G06F40/279 | Recognition of textual entities | NER |
| G06F18/00 | Pattern recognition | 樣式識別 |

### G06V — Image or video recognition

| Code | 內容 | 對應主題 |
|---|---|---|
| G06V10/00 | Image acquisition | 影像取得 |
| G06V10/82 | Arrangements for image recognition using neural networks | LVM / ViT 應用 |

---

## A61 — Medical or Veterinary Science(EEG / BCI 大宗)

### A61B5 — Measuring for diagnostic purposes

| Code | 內容 | 對應主題 |
|---|---|---|
| **A61B5/24** | **Detecting, measuring, recording bioelectric signals** | **EEG / EMG / ECG 總綱** |
| A61B5/316 | EEG specifically(腦電) | **EEG 量測** |
| A61B5/369 | Detecting evoked responses | ERP |
| A61B5/372 | Analysis of electroencephalograms | **EEG 訊號分析** |
| A61B5/374 | Detecting analysis of EEG of a sleep state | 睡眠 EEG |
| A61B5/377 | Analysis of EEG patterns to diagnose | EEG 診斷 |
| A61B5/378 | Visual evoked responses | VEP |
| A61B5/383 | Methods or apparatus thereof, e.g., display, computing | EEG 處理 / 計算 |

### A61N — Electrotherapy; Magnetotherapy

| Code | 內容 |
|---|---|
| A61N1/36 | Applying electric currents by contact electrodes | 神經刺激 |

---

## H04 — Electric Communication Technique

| Code | 內容 |
|---|---|
| H04L9/00 | Cryptographic mechanisms | 加密 / 隱私 ML |
| H04W4/00 | Services specially adapted for wireless networks | 無線應用 |

---

## 使用建議

1. **CPC 是技術專利的「ASJC」**:申請或閱讀專利時必填
2. **填葉節點代碼最具體**(`G06N3/02` 而非 `G06N`)——audit 時可用前綴自動切出 section/class/subclass
3. **多分類常見**:一個 EEG ML 專利通常同時 `G06N3/02 + A61B5/372 + A61B5/383`
4. **正則格式**:`^[A-H]\d{2}[A-Z]\d+(/\d+)?$`(M1 validator 用)
5. **不確定時**:用 [USPTO CPC Scheme search](https://www.uspto.gov/web/patents/classification/cpc/html/cpc.html) 查

---

## 完整列表來源

- [USPTO CPC Definitions](https://www.uspto.gov/web/patents/classification/cpc.html)
- [EPO CPC Browser](https://worldwide.espacenet.com/patent/cpc-browser)
- M2 MCP 會加 `lookup_cpc(keyword)` tool 做關鍵字搜尋
