---
schema_version: "1.0"
id: B01_LLM_Training_System
type: body
name: "LLM Training System"
description: "用大規模文本訓練出能解決開放任務的通用模型,並對齊到能與人協作"

# === 三層 Tag ===
asjc: [1702, 1706]
asjc_label: [AI, CS-Apps]
tags: [LLM, foundation-model, training, alignment]

# === 領域 / 主題 ===
domain: [AI]

# === 生命週期 ===
status: stable
created: 2026-05-01
updated: 2026-05-04

# === Body 專屬 ===
body_role: descriptive
modules: [F01_Architecture, F02_Scaling_Theory, F03_Data_Engineering, F04_Training_Methodology, F05_Post-Training, F06_Evaluation, F07_Cross-Domain_Integration]
feedback_loops:
  - "Self-play / RLVR creates data → improve model → produce better data"
  - "Eval reveals contamination → modify benchmark → LiveBench rolling update"
  - "Capability eval reverses architecture choice (e.g., long-context → RoPE extension)"

# === 跨層連結 ===
related_planes: [F01_Architecture, F02_Scaling_Theory, F03_Data_Engineering, F04_Training_Methodology, F05_Post-Training, F06_Evaluation, F07_Cross-Domain_Integration]
related_body: [B99_Research_Programme_Roadmap]
---

# Body B01: LLM Training System(客觀重建)

> **角色**:descriptive — 教科書視角的領域標準系統
> **30 秒摘要**:LLM 訓練 = 用 trillion-token 規模文本資料 + decoder-only transformer + multi-stage pretraining → SFT → RLVR pipeline,目標是能解開放任務並對齊人類偏好。

---

## Q1. 核心目標

**一句話**:訓練一個能解決開放任務、對齊到人類效用、在可驗證任務上突破能力上限的通用模型。

**歷史演化**:

| 時代 | 核心目標 | 主導方法 | 主導點 |
|---|---|---|---|
| 2017-2020 | 最小化驗證 loss | 預訓練 | [[P01_Transformer]] [[P02_BERT]] |
| 2020-2023 | compute-optimal 規模化 | scaling laws + frontier 訓練 | [[P14_Chinchilla_Scaling_Law]] |
| 2023-2024 | 對齊人類偏好 | SFT + RLHF + DPO | [[P25_RLHF]] [[P26_DPO]] |
| 2024-2026 | **能力創造 + 對齊雙標準** | RLVR + 多階段 + 高品質資料 | [[P27_RLVR]] [[P29_DeepSeek-R1-Zero]] |

**當前(2026)目標形式化**:訓練模型,使其在 (a) 開放對話 / 創意任務上對齊到人類偏好(主觀效用)+ (b) 數學 / 程式 / formal proof 等可驗證任務上達到並超越人類專家水準(客觀正確性)+ (c) 可接受的訓練與部署成本下。

---

## Q2. 主要模組(7 個面)

| 面 ID | 名稱 | 系統角色 |
|---|---|---|
| [[F01_Architecture]] | 架構 | 物理層(神經網路結構) |
| [[F02_Scaling_Theory]] | 擴展理論 | **規劃層**(forward planning) |
| [[F03_Data_Engineering]] | 資料工程 | 燃料層(token 供應) |
| [[F04_Training_Methodology]] | 訓練方法論 | 工序層(多階段流水線) |
| [[F05_Post-Training]] | 後訓練 | 轉化層(對齊 + 推理) |
| [[F06_Evaluation]] | 評估方法論 | **回饋層**(backward feedback) |
| [[F07_Cross-Domain_Integration]] | 跨域整合 | **體最強形態**(latticework) |

**結構觀察**:F01-F05 是縱向流水線(資料 → 模型);F02 + F06 是橫向控制(規劃 + 回饋);F07 是跨域投影。

---

## Q3. 模組順序

### 設計階段(離線規劃)
```
F02 Scaling Theory(給定 compute C → 推薦 N、D)
        │
        ▼
F01 Architecture(根據 N 選 dense / MoE / 7 件套)
        │
        ▼
F03 Data(根據 D 規劃 token 配比)
```

### 執行階段(訓練流水線)
```
F03 Data → F01 Arch → F04 Pretraining → F04 Mid-training → F04 Annealing
                                                                    │
                                                                    ▼
F06 Eval ←─── F05 Post(SFT → DPO → RLVR) ←─────────────────────────┘
```

---

## Q4. 各模組 I/O

| 模組 | Input | Output |
|---|---|---|
| F03 Data | raw web/books/code | curated tokens |
| F04 Pretraining | tokens + base arch | base model |
| F05 SFT | base + 指令資料 | aligned model |
| F05 RLVR | aligned + 可驗證獎勵 | reasoning model |
| F06 Eval | 任一模型 | 能力分數 + 弱點報告 |

---

## Q5. 模組間互相影響

- **評估結果 → 架構決策**:encoder-only 1B plateau 推動轉向 decoder-only
- **資料品質 → 模型能力**:2023 後 data 取代 architecture 成為主槓桿
- **後訓練可達成的提升 → 預訓練 base 該保留什麼能力**

---

## Q6. 回饋循環(這是 3D 的精髓)

1. **Self-play / RLVR 創造資料 → 改進模型 → 產生更好資料**(R1 的核心循環)
2. **Eval 揭露 contamination → 修改 benchmark 設計 → LiveBench 滾動更新**
3. **能力評估反推架構**(如 long-context eval → 推動 RoPE extension 研究)

---

## Q7. 解決真實問題

### 純應用
- chatbot、coding agent、search、文檔處理、翻譯

### 跨域應用(體最強形態)
- 把這整套系統的方法論套到 EEG 領域 → 對應 [[B99_Research_Programme_Roadmap]] 與 [[F07_Cross-Domain_Integration]]
- EEG 目前只有「自監督預訓練」這一個模組,後面 4 個模組(訓練配方、後訓練、RLVR、評估方法論)幾乎空白
- **這個跨域應用是 Cary 研究的本質——把 LLM 的「體」當工具,去填 EEG 的缺口**

---

## 系統演化的下一步(2026+)

- **多模態統一**:LLM/LVM/LSM/LEM 的 Body 收斂成一個 unified Body
- **Agent 化**:LLM Body 加上 tool use / planning / memory 模組
- **效率突破**:1B 參數的 frontier-grade 推理,用於邊緣裝置

---

<!--
這是一張 example Body 卡(從 LLM KB 改寫,frontmatter 已對齊新 canonical schema)。
完整原始版本見:10_Research/20260501_llm-pretraining-sota/notes/knowledge_system/40-Body/B01_LLM_Training_System_Body.md
-->
