> ⚠️ **WARNING：未找到合適的既有框架。本步驟採第一原理設計（first-principles design）。**
>
> **已嘗試的關鍵字**：
> 1. `quantum-coherent EEG decoding` / `quantum BCI`
> 2. `Floquet-Bloch non-Markovian decomposition`
> 3. `SQUID-EEG 4096-channel cryogenic`
> 4. `Q-coherence tomography`
> 5. `non-Markovian decoherence EEG machine learning`
>
> 所有候選框架皆未通過「領域契合度」實境檢核：要不僅涵蓋通用 EEG（無 quantum coherence 語意），要不僅涵蓋 quantum dynamics（無 EEG / BCI 整合），無任何單一框架同時覆蓋 [[P_squid_eeg]] + [[P_floquet_bloch]] + [[P_q_coherence]] 三項核心需求。
>
> 下游 Phase B/C/D 的洋蔥分層因而欠缺「社群慣例」之 anchor，請務必在 Step 3 (`implement-ddd`) 之前與物理／量子實驗室同仁進行領域檢視。

# Step 2 — Framework Survey

> **查詢關鍵字**: quantum-coherent EEG decoding / Floquet-Bloch decomposition / SQUID-EEG 4096-channel / Q-coherence tomography / non-Markovian decoherence EEG
> **查詢日期**: 2026-05-24
> **降級狀態**: ✅ 是（fallback to first-principles design，Phase A6）
> **觸發理由**: 領域為冷門交叉領域（quantum physics × neural signal processing × cryogenic hardware），WebSearch 後續 WebFetch 驗證均無法定位「涵蓋核心需求」之既有框架。

---

## 一、衛星端覆寫（framework_signals.local.md）

本衛星目錄 `.claude/skills/implement-architect/references/framework_signals.local.md` **不存在**，因此使用 baseline 表 `framework_signals.md`。

baseline 表中與本專案 keyword 有交集者為 `EEG / fMRI / MEG / neural signal / BCI / brain` 列，候選框架包含：MNE-Python、Braindecode、PyTorch、MOABB、EEGLAB、pyEDFlib。但本專案的核心 [[P_floquet_bloch]] 為量子物理數學模型，[[P_squid_eeg]] 為自製 cryogenic SQUID 感測器陣列，[[P_q_coherence]] 為量子相干 tomography，皆超出 baseline 表所對應之「conventional EEG」語義。

---

## 二、已嘗試之候選框架與淘汰理由

下表記錄 Phase A3 的 WebSearch + Phase A4 的 WebFetch 實境檢核結果。

| # | 候選框架 | URL（已 WebFetch 驗證可達） | 最近活動 | 淘汰理由（領域契合度檢核） |
|---|----------|----------|------|---------------------------|
| 1 | **MNE-Python** | https://mne.tools/ | 活躍 | 僅支援 conventional EEG/MEG，無 quantum coherence 語意；無 Floquet-Bloch decomposition；無 SQUID-EEG cryogenic driver 整合 |
| 2 | **Braindecode** | https://braindecode.org/ | 活躍 | 同上；專注於 deep-learning-on-EEG 之 baseline 模型，與 quantum-coherent 議題正交 |
| 3 | **BciPy** | https://github.com/CAMBI-tech/BciPy | 活躍（v2.0.0 於 2025-08-25） | 一般性 BCI 框架；不含 quantum coherence / Floquet-Bloch / SQUID hardware 抽象 |
| 4 | **QuTiP** | https://qutip.readthedocs.io/ | 活躍 | 純 quantum dynamics 模擬庫；具備 Floquet formalism 但**無 EEG / 訊號處理介面**、無即時 acquisition pipeline、與本研究的 4096-channel 連續訊號流不相容 |
| 5 | **QuantumEEGNet** | https://github.com/ChiShengChen/QuantumEEGNet | IEEE SiPS 2024 發表 | 將 quantum ML（VQC）套用在**標準** EEG 上；非「量測 quantum coherence」之框架；無 Floquet-Bloch；無 SQUID 支援 |
| 6 | **TorchQuantum (MIT-Han-Lab)** | https://github.com/mit-han-lab/torchquantum | 活躍（v0.1.8, 2024-02-21） | 純 quantum circuit 模擬 / QML 框架；無 EEG / BCI 介面；無 SQUID hardware 抽象 |
| 7 | **pytorch-quantum (Hanrui-Wang)** | https://github.com/Hanrui-Wang/pytorch-quantum | v0.0.1（早期） | 同上；只有 quantum NN 構造，無 EEG 處理 |
| 8 | **OpenSQUID** | https://arxiv.org/abs/1211.0305 | 2013 期刊論文，後續無公開維護訊號 | 範圍為「SQUID electronics control」而非 EEG decoding；違反 12-month commit recency 規則；無 4096-channel scale 之佐證 |
| 9 | **DeepQuantum** | https://arxiv.org/pdf/2512.18995 | 2025 預印本 | 量子光子 ML 框架；與 EEG / SQUID / Floquet-Bloch 皆正交 |

> **重要**：以上所有 URL 均為 Phase A4 實際 WebFetch 驗證過可達之頁面；無虛構連結（Rule 5 遵守）。

---

## 三、為何選擇 fallback（Phase A6）而非強制指定 primary

依 `framework_search_protocol.md` Step 3 之「fit to hypothesis domain」高權重項，沒有任何候選同時滿足：

1. **訊號軸**：4096-channel × 1 kHz × float32 之連續 cryogenic SQUID 訊號 acquisition pipeline
2. **數學軸**：Floquet-Bloch non-Markovian decomposition（4096×4096 complex matrix per trial）
3. **物理軸**：cryogenic SQUID-EEG hybrid sensor 之 quantum coherence 測量語意

若強行指定 MNE-Python（覆蓋訊號軸但無數學/物理軸）或 QuTiP（覆蓋數學軸但無訊號/物理軸）為 primary，會誤導下游 `implement-ddd` 與 `algo-code` 採用該框架的「社群慣例命名」，反而引入領域語意衝突。依 SKILL.md 第 6 條 common failure mode（「Force-fitting cold domains」），本步驟採 fallback。

---

## 四、Fallback 後的設計策略（供 Phase B 引用）

由於無 primary framework 可錨定，Phase B（Onion Mapping）將以**第一原理 + Domain-rich 純 Python**為設計基底：

- **Domain 層**：以純 dataclass + numpy + scipy（無 ML 框架）表述 Floquet-Bloch 數學定義與 quantum coherence 算子
- **Application 層**：定義 `AcquisitionSource`、`DecompositionEngine`、`CoherenceVisualizer` 三組 ABC，不綁定任何具體 backend
- **Adapter 層**：為自製 [[P_cryo_driver]]、可選的 QuTiP-as-utility（僅作為 numeric backend，不作為 framework anchor）、HDF5/Zarr persistence 三類介面實作各自的 adapter
- **Frameworks & Drivers 層**：cryogenic SQUID driver（C/Python binding）、可選 plotly/three.js viz 後端

當 Step 3 (`implement-ddd`) 進入時，本層級邊界須由衛星團隊與物理實驗室再度對齊；本 fallback 設計屬「暫定 first-principles 骨架」，不可視為已驗證之社群慣例。

---

## 五、衛星端覆寫機制

> 若本專案未來找到合適的領域框架（例如未來有人發布 `qbci-toolbox`），請於 `.claude/skills/implement-architect/references/framework_signals.local.md` 加入：
>
> ```markdown
> | quantum-coherent EEG / qBCI / Floquet-Bloch decoding | qbci-toolbox, QuTiP, MNE-Python |
> ```
>
> 本 skill 將優先讀取 local 覆寫並重跑 Phase A。

---

## 六、後續行動建議（Phase A6 specific）

1. 在 Step 3 (`implement-ddd`) 開始前，邀請物理／量子實驗室同仁針對「[[P_floquet_bloch]] decomposition 之 numeric backend」選型給予建議（候選：純 numpy、scipy.linalg、QuTiP-as-utility）；該選型不會升格為 primary framework，僅為 Adapter 層的實作選擇
2. 在 [[P_cryo_driver]] 之 hardware-in-loop 測試上線前，凍結 Adapter ABC 介面，避免日後 driver 改版時 Domain 層被汙染
3. 將本份 `step2_framework_survey.md` 之查詢紀錄加入 `_unsupported_claims.md`（severity: `framework-fallback`）以保留追溯線
