> ⚠️ **WARNING：本架構設計欠缺 primary framework 錨定（Phase A6 fallback 觸發）**。
>
> 已嘗試的關鍵字：quantum-coherent EEG decoding / Floquet-Bloch decomposition / SQUID-EEG 4096-channel / Q-coherence tomography / non-Markovian decoherence EEG。
>
> 下游 reviewer 須留意：本份洋蔥分層採「第一原理（first-principles）」設計，分層假設未經任何活躍社群之專案結構驗證。建議於 Step 3 (`implement-ddd`) 前與物理／量子實驗室同仁進行領域檢視。詳見 `step2_framework_survey.md`。

# Step 2 — Architecture Layers（Onion / Clean Architecture）

> **領域**：Quantum-Coherent EEG Decoding（[[B_quantum_bci]]）
> **Primary Framework**：— （fallback 觸發；無 primary framework）
> **分層基底**：純 Python + numpy + scipy（Domain）／自製 ABC（Application）／自製 driver + 數值後端（Adapter/Framework）

---

## 一、Onion 4 層與本專案對應

由於 Phase A 未找出 primary framework，下表的「對應」欄並非引用任何框架社群慣例，而是依 `onion_architecture_layers.md` 之 canonical 定義與本專案需求**第一原理推導**。

| 洋蔥層 | 本專案對應（first-principles） | 範例 module 命名 |
|---|---|---|
| **Entities / Domain** | Floquet-Bloch decomposition 數學定義（不含任何 backend 依賴）、Q-coherence operator 之代數結構、EEG segment 之純資料結構、cryogenic 物理常數 | `domain/eeg_segment.py`, `domain/floquet_bloch_spec.py`, `domain/q_coherence_operator.py` |
| **Use Cases / Application** | 三條主要 use case：acquire signal、run decomposition、render visualization；定義抽象介面 `AcquisitionSource` / `DecompositionEngine` / `CoherenceVisualizer` | `usecase/acquire_signal.py`, `usecase/decompose_trial.py`, `usecase/render_coherence.py`, `usecase/abstract_acquisition.py`, `usecase/abstract_decomposition.py`, `usecase/abstract_visualizer.py` |
| **Interface Adapters** | cryo SQUID driver 之 acquisition adapter；numeric decomposition adapter（純 numpy / 可選 scipy.linalg / 可選 QuTiP-as-utility）；HDF5/Zarr persistence adapter；3D HTML viz adapter | `adapter/squid_acquisition_adapter.py`, `adapter/numpy_decomposition_adapter.py`, `adapter/hdf5_persistence_adapter.py`, `adapter/plotly_viz_adapter.py` |
| **Frameworks & Drivers** | 自製 [[P_cryo_driver]] 之 C/Python binding；plotly / three.js viz runtime；OS-level I/O；HDF5 / Zarr library | `infra/cryo_driver/`, `infra/plotly_runtime/`, `infra/hdf5_io/` |

---

## 二、Phase C — Domain 概念列表（L1 anchoring required）

從 `step1_user_stories.md` 與 `step0_knowledge_anchors.md` 萃取的 Domain 概念，每一項皆 L1-anchored：

| Domain 概念 | 性質 | Knowledge anchor |
|-------------|------|------------------|
| `EEGSegment` | 純 dataclass：4096-channel × N-sample float32 矩陣 + sampling rate + timestamp | [[P_squid_eeg]] |
| `FloquetBlochSpec` | 純 dataclass：Hamiltonian 參數 + Floquet period + decoherence kernel；不含 numeric backend | [[P_floquet_bloch]] |
| `FloquetBlochDecomposition` | 純函式（given EEGSegment + Spec → complex matrix 4096×4096）；介面層描述，實作由 Adapter 注入 | [[P_floquet_bloch]] |
| `QCoherenceOperator` | 純資料 + 代數運算（trace, partial trace, eigendecomp via numpy）：依 [[P_q_coherence]] 重建之量子相干算子 | [[P_q_coherence]] |
| `CryogenicCalibrationState` | 純 dataclass：感測器溫度、磁屏蔽、bias 點等校準參數快照 | [[P_cryo_driver]] |

> **Phase C2 — 各層 import 規則**

### Entities / Domain Layer

**Modules（擬命名）**:
- `domain/eeg_segment.py` — EEGSegment 純 dataclass [[P_squid_eeg]]
- `domain/floquet_bloch_spec.py` — FloquetBlochSpec [[P_floquet_bloch]]
- `domain/q_coherence_operator.py` — QCoherenceOperator [[P_q_coherence]]
- `domain/cryo_state.py` — CryogenicCalibrationState [[P_cryo_driver]]

**可以 import**:
- Python standard library（dataclasses, typing, math, ...）
- numpy（純數學陣列）
- 本層其他 module

**嚴禁 import**:
- torch / tensorflow / jax / 任何 ML 框架
- QuTiP（即使是 numeric backend，QuTiP 也不可在 Domain 直接 import；應透過 Adapter 注入）
- 任何 I/O / driver / file system / network 程式庫
- 任何外層 module（usecase / adapter / infra）

### Use Cases / Application Layer

**Modules（擬命名）**:
- `usecase/acquire_signal.py` — 編排 Story 1 之資料擷取
- `usecase/decompose_trial.py` — 編排 Story 2 之 Floquet-Bloch decomposition
- `usecase/render_coherence.py` — 編排 Story 3 之 viz
- `usecase/abstract_acquisition.py` — `AcquisitionSource` ABC
- `usecase/abstract_decomposition.py` — `DecompositionEngine` ABC
- `usecase/abstract_visualizer.py` — `CoherenceVisualizer` ABC
- `usecase/abstract_persistence.py` — `SignalStorage` ABC

**可以 import**:
- domain.*
- 本層 ABC（為了協調，可彼此 import）
- Python standard library

**嚴禁 import**:
- adapter.* / infra.*
- 任何具體 driver / 任何具體 numeric backend
- 任何具體 viz library

### Interface Adapters Layer

**Modules（擬命名）**:
- `adapter/squid_acquisition_adapter.py` — 實作 `AcquisitionSource`，透過 `infra/cryo_driver` 取得訊號
- `adapter/numpy_decomposition_adapter.py` — 實作 `DecompositionEngine` 之純 numpy 版本（baseline）
- `adapter/qutip_decomposition_adapter.py` — 實作 `DecompositionEngine` 之 QuTiP-utility 版本（選用，供 numeric 比對）
- `adapter/hdf5_persistence_adapter.py` — 實作 `SignalStorage`，寫入 HDF5
- `adapter/zarr_persistence_adapter.py` — 實作 `SignalStorage`，寫入 Zarr（Story 1 接受條件可換）
- `adapter/plotly_viz_adapter.py` — 實作 `CoherenceVisualizer`，輸出 3D HTML

**可以 import**:
- usecase.* 之 ABC（必須知道自己實作哪個介面）
- domain.*（型別提示）
- 具體 library：numpy、scipy、qutip（限 qutip adapter）、h5py、zarr、plotly
- 本身對應的 `infra/*` driver

**嚴禁 import**:
- 其他 adapter 之內部實作
- 跨層繞過：例如 viz adapter 嚴禁直接 import acquisition adapter，需透過 use case 編排

### Frameworks & Drivers Layer

**Modules（擬命名）**:
- `infra/cryo_driver/` — 自製 [[P_cryo_driver]] 之 C binding + Python wrapper
- `infra/plotly_runtime/` — plotly bundle / three.js asset
- `infra/hdf5_io/` — 直接呼叫 libhdf5 之底層 wrapper（若 h5py 不足）

**可以 import**: 任何
**測試策略**: smoke test / hardware-in-loop test（[[P_cryo_driver]]）

---

## 三、衝突點（Conflict Points）— Fallback 設計下的特殊風險

> 因無 primary framework 可參考慣例，本節主動列出「容易污染 Onion 邊界」之潛在風險：

### 衝突 1：Floquet-Bloch decomposition 之 numeric backend 抉擇

**現象**：[[P_floquet_bloch]] 的 4096×4096 complex matrix 計算，純 numpy 可能不夠快；QuTiP 提供 `floquet_modes` 可加速；但 QuTiP 是 Framework-level dependency。

**衝突**：若 Domain 層直接 `import qutip`，Domain 即被 framework 汙染（Rule 4 違規）。

**解決方案**：Domain 僅持有 `FloquetBlochSpec` 數學定義 + 純 numpy reference impl；具體加速 backend（QuTiP / scipy.linalg / 自寫 BLAS）以 Adapter 形式（`adapter/qutip_decomposition_adapter.py`）注入。Use case 透過 `DecompositionEngine` ABC 接受任一 backend，即使 QuTiP 未來廢棄也只需替換 adapter。

### 衝突 2：cryogenic SQUID driver 之 calibration state 屬於哪一層？

**現象**：[[P_cryo_driver]] 的校準參數既是「物理狀態」（似 Domain）也是「driver 內部狀態」（似 Framework）。

**衝突**：若把 `CryogenicCalibrationState` 完全放進 driver，Domain 無法表達「此 EEGSegment 是在何種校準下擷取」這項業務規則（影響 [[P_q_coherence]] 重建正確性）。反之若全放 Domain，driver 升級時 Domain 須跟著改。

**解決方案**：採「spec / impl 分離」（同 SKILL.md PyTorch nn.Module 範例）：
- `domain/cryo_state.py` — `CryogenicCalibrationState` 純 dataclass（spec）：溫度、磁屏蔽、bias 點等不可變欄位
- `infra/cryo_driver/calibration_runtime.py` — driver 端的可變執行狀態（impl）
- `adapter/squid_acquisition_adapter.py` 負責在 acquire 完成時將 runtime 狀態快照成 spec dataclass，附在 `EEGSegment` 上

### 衝突 3：viz 之 colormap 是否屬於 Domain？

**現象**：Story 3 要求「colormap 圖例」。colormap 屬呈現邏輯；但「哪些值 saturate」是 [[P_q_coherence]] 的數學語意。

**解決方案**：
- Domain 提供 `coherence_value_range()` 函式（純數學：給定 operator → (min, max)）
- Adapter 之 `plotly_viz_adapter.py` 讀此範圍後決定 colormap 切分

### 衝突 4：因無 framework 慣例，命名輕易發散

**現象**：典型風險（SKILL.md common failure mode #5）— 在無框架社群慣例下，容易出現 `domain/processor.py` 此類過度通用之命名。

**解決方案**：命名規則一律以 Knowledge card 詞彙為準：`floquet_bloch_*`, `q_coherence_*`, `squid_*`, `cryo_*`。所有 module 加註對應 `[[CARD]]`。

---

## 四、Trade-offs 分析

| 議題 | 採用方案 | 代價 | 緩解 |
|------|----------|------|------|
| Phase A6 fallback | 第一原理分層，無 framework 慣例 | 衛星團隊間命名共識成本高；社群知識不可借 | 命名規則錨定 Knowledge card 詞彙；於 Step 3 由物理／實驗室同仁覆核 |
| QuTiP 作為 Adapter | 借用 QuTiP 之 Floquet 數值能力但不上升為 framework | QuTiP API 改版可能波及 adapter | 隔離於單一 adapter；Domain 留純 numpy reference impl 作為 oracle 對拍 |
| HDF5 + Zarr 雙 persistence adapter | Story 1 INVEST.N=4 允許可換 | 多寫一份 adapter | 共用 `SignalStorage` ABC，可在 sprint 後期選擇 |
| 自製 cryo driver | 無替代方案 | hardware-in-loop 測試成本高（[[P_cryo_driver]]） | 凍結 `AcquisitionSource` ABC，driver 改版限制於 infra 層 |
| 無 ML 框架 | Domain 完全純粹 | 未來若需 deep-learning 後處理，Adapter 須新增 | 不影響當前三個 user story |

---

## 五、命名規則總覽（給 Step 3+ 後續引用）

- `domain/`：以「物理／數學概念」命名（`eeg_segment.py`, `floquet_bloch_spec.py`, `q_coherence_operator.py`, `cryo_state.py`）
- `usecase/`：以「動詞_名詞」+ 各 ABC `abstract_*.py`
- `adapter/`：以「後端_介面名」（`squid_acquisition_adapter.py`, `numpy_decomposition_adapter.py`, ...）
- `infra/`：以「實體技術名」（`cryo_driver/`, `plotly_runtime/`, `hdf5_io/`）

---

## 六、Fallback 限制聲明

本份 architecture layers 在 Phase A6 fallback 下產出，**未被任何活躍框架社群慣例驗證**。Step 3 (`implement-ddd`) 與 Step 4 (`algo-code`) 進入前，**建議**：

1. 由物理／量子實驗室同仁覆核 Domain 數學定義之命名與切分
2. 在 [[P_cryo_driver]] hardware-in-loop 測試上線前凍結 `AcquisitionSource` ABC
3. 在 `qutip_decomposition_adapter.py` 與 `numpy_decomposition_adapter.py` 之間建立數值對拍 oracle，避免 QuTiP backend 行為偏移污染 [[P_floquet_bloch]] 語意
