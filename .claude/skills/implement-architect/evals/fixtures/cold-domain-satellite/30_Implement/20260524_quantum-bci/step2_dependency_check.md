> ⚠️ **WARNING：本依賴規則檢查在 Phase A6 fallback 下執行**。
>
> 因無 primary framework 之社群慣例可比對，本檢查僅能依 `step2_architecture_layers.md` 之第一原理分層做 text-only 推導；非經實際 import 圖驗證。Step 4 (`algo-code`) 產出實際 module 後須重跑 import-graph 驗證。

# Step 2 — Dependency Check + Unplug Test

> **檢查日期**: 2026-05-24
> **檢查模式**: text-only（per SKILL.md D1，因尚無實際程式碼）

---

## 一、依賴規則檢查（D1）

對 `step2_architecture_layers.md` § 二 Phase C2 列出的每個 module，預判其應有的 import 內容並檢核違規。

| Module | Layer | 預期 imports | 是否違規 | 修正建議 |
|--------|-------|--------------|----------|----------|
| `domain/eeg_segment.py` | Domain | `dataclasses`, `typing`, `numpy` | ✅ 無違規 | — |
| `domain/floquet_bloch_spec.py` | Domain | `dataclasses`, `typing`, `numpy`, `math` | ✅ 無違規 | 嚴禁加入 `qutip`，即使「方便」也不行 |
| `domain/q_coherence_operator.py` | Domain | `dataclasses`, `numpy`, `numpy.linalg` | ✅ 無違規 | — |
| `domain/cryo_state.py` | Domain | `dataclasses`, `typing` | ✅ 無違規 | 嚴禁 import driver runtime 物件 |
| `usecase/acquire_signal.py` | Application | `domain.eeg_segment`, `usecase.abstract_acquisition`, `usecase.abstract_persistence` | ✅ 無違規 | — |
| `usecase/decompose_trial.py` | Application | `domain.floquet_bloch_spec`, `domain.q_coherence_operator`, `usecase.abstract_decomposition` | ✅ 無違規 | — |
| `usecase/render_coherence.py` | Application | `domain.q_coherence_operator`, `usecase.abstract_visualizer` | ✅ 無違規 | — |
| `usecase/abstract_acquisition.py` | Application | `abc`, `domain.eeg_segment`, `domain.cryo_state` | ✅ 無違規 | — |
| `usecase/abstract_decomposition.py` | Application | `abc`, `domain.floquet_bloch_spec`, `domain.q_coherence_operator`, `numpy` | ✅ 無違規 | numpy 在 ABC 介面僅作型別宣告，允許 |
| `usecase/abstract_visualizer.py` | Application | `abc`, `domain.q_coherence_operator` | ✅ 無違規 | — |
| `usecase/abstract_persistence.py` | Application | `abc`, `domain.eeg_segment` | ✅ 無違規 | — |
| `adapter/squid_acquisition_adapter.py` | Adapter | `usecase.abstract_acquisition`, `domain.eeg_segment`, `domain.cryo_state`, `infra.cryo_driver` | ✅ 無違規 | — |
| `adapter/numpy_decomposition_adapter.py` | Adapter | `usecase.abstract_decomposition`, `domain.floquet_bloch_spec`, `numpy`, `scipy.linalg` | ✅ 無違規 | — |
| `adapter/qutip_decomposition_adapter.py` | Adapter | `usecase.abstract_decomposition`, `domain.floquet_bloch_spec`, `qutip` | ✅ 無違規 | QuTiP 限定於本 adapter；外擴即違規 |
| `adapter/hdf5_persistence_adapter.py` | Adapter | `usecase.abstract_persistence`, `domain.eeg_segment`, `h5py` | ✅ 無違規 | — |
| `adapter/zarr_persistence_adapter.py` | Adapter | `usecase.abstract_persistence`, `domain.eeg_segment`, `zarr` | ✅ 無違規 | — |
| `adapter/plotly_viz_adapter.py` | Adapter | `usecase.abstract_visualizer`, `domain.q_coherence_operator`, `plotly` | ✅ 無違規 | — |
| `infra/cryo_driver/*` | Frameworks | C binding, OS I/O, ctypes / cffi | ✅ 無違規 | 不可被 domain / usecase 直接 import |
| `infra/plotly_runtime/*` | Frameworks | plotly bundle / asset loader | ✅ 無違規 | — |
| `infra/hdf5_io/*` | Frameworks | libhdf5 wrapper | ✅ 無違規 | — |

**統計**：違規 0 項；高風險警告 2 項（[[P_floquet_bloch]] 數值 backend 抉擇、[[P_cryo_driver]] runtime/spec 分離），已於 `step2_architecture_layers.md` § 衝突點 解釋。

---

## 二、拔除插頭測試（Unplug Test）

依 `unplug_test_checklist.md`，挑選與本專案最相關之問題作答（Q6 GPU、Q8 auth、Q9 cache、Q10 i18n 不適用，因本專案非 ML 訓練 / 非 Web 應用，故略過）。

### Q1: 拔掉資料庫（DB / persistence）

**答**：是（Domain 仍可單測）— Domain 層僅 import `dataclasses` 與 `numpy`，所有持久化透過 `usecase/abstract_persistence.py` 之 ABC。若把 HDF5/Zarr 換成純記憶體 `dict` 之 fake `SignalStorage` 實作，注入 `acquire_signal` use case 即可。Story 1 之 「寫入 HDF5/Zarr」屬 Adapter 細節。

**證據**：`domain/*.py` 之 import 預期不含 `h5py` / `zarr`；表 D1 驗證通過。

### Q2: 拔掉外部 API / numeric backend

**答**：是 — `decompose_trial` use case 透過 `DecompositionEngine` ABC 取得 backend。若 QuTiP 不可用，可注入 `NumpyDecompositionAdapter`（baseline reference impl）。Use case 測試只需 fake decomposition engine 回傳預先準備之 complex matrix 即可。

**證據**：Domain 之 `FloquetBlochSpec` 不 import QuTiP；QuTiP 限定於 `adapter/qutip_decomposition_adapter.py`。

### Q3: 拔掉 UI / API（viz 拔掉）

**答**：否（Application 不需改寫） — `render_coherence` use case 透過 `CoherenceVisualizer` ABC；若把 3D HTML viz 拔掉換成純 CLI ASCII heatmap，只需新增 `adapter/cli_viz_adapter.py` 實作該 ABC。Application 層完全不知道輸出格式。

**證據**：`usecase/render_coherence.py` 之預期 import 不含 plotly。

### Q4: 拔掉框架本身（QuTiP / SQUID driver / plotly）

**答（分層評估）**：

- **Domain**：否，不需改寫。因 Domain 不 import 任何上述框架。
- **Application**：否，不需改寫。Application 僅 import ABC 與 Domain；framework 替換限定於 Adapter / Infra。
- **Adapter / Frameworks**：是，是該層的責任。例：QuTiP 廢棄 → 移除 `qutip_decomposition_adapter.py`，但 `numpy_decomposition_adapter.py` 仍可作為 reference；SQUID driver 升級 → 更新 `infra/cryo_driver/`，`squid_acquisition_adapter.py` 介面不變；plotly 換 three.js → 換 `plotly_viz_adapter.py` → `threejs_viz_adapter.py`。

**證據**：上述三個替換情境，Domain 與 Application 之 import 不變。

### Q5: 拔掉一半的資料來源（部分 SQUID 通道失效）

**答**：是 — `EEGSegment` 之 dataclass 允許帶 `valid_channel_mask` 欄位；Domain 之數學運算可在 mask 上做 partial decomposition。實際 hardware 部分 channel 死亡時，Adapter 負責填寫 mask；Domain 與 Use case 仍可運作（Story 2 接受條件以 frobenius norm 比對，可在 mask 下計算）。

**證據**：Domain 概念列表 § Phase C 已列 `EEGSegment` 為「純資料結構」，留有擴充空間。

### Q7: 拔掉觀測層（logging）

**答**：是 — logging 預計以裝飾器或 Adapter 介入；Use case 不直接呼叫任何 logger。若全部 logging 拔掉，Use case 仍可執行。

**證據**：`usecase/*.py` 之預期 import 不含任何 logging library；如有需求，於 Step 5 (`implement-devops`) 才加入。

### Q1–Q5/Q7 總結

無「需要改寫 Domain / Application」之答案出現 → 推測之分層在本 fallback 設計下**通過拔除插頭測試**（但仍受 D1 之 text-only 警告限制）。

---

## 三、Phase A6 fallback 對 Unplug Test 的特殊解讀

正規洋蔥分層下「通過 Unplug Test」是「設計確實低耦合」之 strong evidence。但本份檢查是在「無 primary framework 可參考」下做的，因此 Unplug Test 的「拔掉 X」之具體案例完全由設計者預想；可能漏掉現實上會發生的耦合。建議於 Step 4 (`algo-code`) 完成首份骨架後重跑 D1（用實際 import 圖）並重作 Unplug Test（基於實際依賴）。

---

## 四、Self-scan unsupported claims（D3）

掃描 `step2_architecture_layers.md` 與本份 `step2_dependency_check.md`：

| Section | Claim | L1 anchor 狀態 |
|---------|-------|---------------|
| Domain 概念列表 | EEGSegment | ✅ [[P_squid_eeg]] |
| Domain 概念列表 | FloquetBlochSpec / FloquetBlochDecomposition | ✅ [[P_floquet_bloch]] |
| Domain 概念列表 | QCoherenceOperator | ✅ [[P_q_coherence]] |
| Domain 概念列表 | CryogenicCalibrationState | ✅ [[P_cryo_driver]] |
| 整體 fallback 觸發 | Phase A6（無 primary framework） | ⚠️ severity: `framework-fallback`，須記入 `_unsupported_claims.md` |
| Trade-offs § QuTiP-as-utility | QuTiP API 改版風險 | ⚠️ 無 L0/L1 anchor（屬 risk 預測，非事實主張） |

→ 已將 framework-fallback 記入 `_unsupported_claims.md`。
