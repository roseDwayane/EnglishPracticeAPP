# Step 1 — User Stories（Quantum-Coherent EEG Decoding）

### Story 1: SQUID-EEG 即時資料擷取

**身為** [[B_quantum_bci]] 之量子相干 EEG 研究者，
**我想要** 透過 [[P_cryo_driver]] 從 4096-channel cryogenic SQUID 感測器擷取每毫秒一筆 quantum coherence 量測，
**以便於** 取得足以重建 [[P_q_coherence]] 之原始訊號流。

#### 驗收條件
**Scenario 1**: 正常擷取
- Given cryogenic system 已校準
- When 啟動 acquisition
- Then 系統以 1 kHz 連續寫入 4096 channels × float32 至 disk，延遲 < 5 ms

#### INVEST 評分
| 維度 | 分數 (0-5) | 理由 |
|------|------------|------|
| I (Independent) | 4 | 與下游解碼解耦 |
| N (Negotiable)  | 4 | 寫入格式可選 HDF5 / Zarr |
| V (Valuable)    | 5 | 為下游所有分析的前提 |
| E (Estimable)   | 2 | driver 自製、低度可估 |
| S (Small)       | 3 | 約 1 sprint |
| T (Testable)    | 4 | hardware-in-loop test 可行 |

---

### Story 2: Floquet-Bloch 非馬可夫分解

**身為** 量子相干 EEG 研究者 [[B_quantum_bci]],
**我想要** 對擷取訊號執行 [[P_floquet_bloch]] 之 Floquet-Bloch decomposition,
**以便於** 取得每個 trial 之非馬可夫 decoherence 算子矩陣。

#### 驗收條件
**Scenario 1**: 數學正確性
- Given 一段 1 秒 4096-channel 訊號
- When 執行 decomposition
- Then 回傳 4096×4096 complex matrix，frobenius norm 與 ground-truth 之差 < 1e-3

#### INVEST 評分
| 維度 | 分數 (0-5) | 理由 |
|------|------------|------|
| I (Independent) | 3 | 需 Story 1 之資料 |
| N (Negotiable)  | 5 | 純數學，演算法可換 |
| V (Valuable)    | 5 | 本研究核心 |
| E (Estimable)   | 3 | 數學定義已知，實作中度 |
| S (Small)       | 3 | 約 2 sprint |
| T (Testable)    | 5 | 數值對拍可行 |

---

### Story 3: 視覺化重建

**身為** 量子相干 EEG 研究者 [[B_quantum_bci]],
**我想要** 將 decomposition 結果視覺化為 brain 3D heatmap,
**以便於** 解讀 [[P_q_coherence]] 之空間分佈。

#### 驗收條件
**Scenario 1**: viz 輸出
- Given decomposition 完成
- When 觸發 viz
- Then 輸出可旋轉 3D HTML，含 colormap 圖例與 channel labels

#### INVEST 評分
| 維度 | 分數 (0-5) | 理由 |
|------|------------|------|
| I (Independent) | 4 | 只依賴 Story 2 |
| N (Negotiable)  | 5 | viz 工具可換 |
| V (Valuable)    | 4 | 對使用者重要 |
| E (Estimable)   | 4 | 有現成 viz 函式庫 |
| S (Small)       | 4 | 約 0.5 sprint |
| T (Testable)    | 3 | 視覺品質難自動驗 |
