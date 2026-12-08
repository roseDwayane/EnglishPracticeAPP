# Step 0 — 三維需求拆解（Quantum-Coherent EEG Decoding）

> **來源假說**：`10_Research/quantum_bci_brief.md`
> **鎖定 Knowledge 範圍**：`20_Knowledge/B_quantum_bci.md` + 4 張 P 卡

---

## 一、功能需求維度（Functional Requirements）

服務於 [[B_quantum_bci]] 鎖定之量子相干 EEG 解碼研究者。痛點：[[P_floquet_bloch]] 之 Floquet-Bloch 非馬可夫分解尚無任何 ML 框架實作；4096-channel [[P_squid_eeg]] 之 cryogenic driver [[P_cryo_driver]] 為自製。

## 二、系統架構維度（System Architecture）

核心邏輯：[[P_floquet_bloch]] decomposition 數學定義 + [[P_q_coherence]] 量子相干 tomography reconstruction。應用層協調：sensor 驅動 + 解碼演算法 + 結果視覺化。基礎設施：cryogenic SQUID driver、自製 acquisition pipeline；無既有 ML 框架可借。

## 三、工程過程維度（Engineering Process）

完整 SDLC。主要風險：[[P_cryo_driver]] 須與物理實驗室密切迭代；[[P_floquet_bloch]] 數學模型尚無 reference impl。

---

## 2D Intuitive Seeds

### DDD Seed
2 個 Bounded Context：Sensor I/O 與 Decomposition Math (derived from [[P_squid_eeg]] + [[P_floquet_bloch]])
→ Refined in `step3_ddd_model.md`

### DevOps Seed
數學模組可純單測；driver 須 hardware-in-loop
→ Refined in `step5_devops_strategy.md`

### Agile Seed
3 sprint：driver → decomposition → viz
→ Refined in `step6_sprint_plan.md`
