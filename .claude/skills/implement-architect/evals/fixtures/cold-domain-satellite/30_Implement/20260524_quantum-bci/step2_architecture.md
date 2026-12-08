# Step 2 — 系統架構設計（Quantum-Coherent EEG Decoding）

> **來源**：`step1_user_stories.md`（3 個 Story）+ `step0_three_dim_decomposition.md`
> **鎖定 Knowledge 範圍**：`[[B_quantum_bci]]` + `[[P_squid_eeg]]` + `[[P_floquet_bloch]]` + `[[P_q_coherence]]` + `[[P_cryo_driver]]`
> **架構風格**：Onion / Clean Architecture（4 層 + 依賴法則）
> **冷領域聲明**：本領域**無單一既有 ML/科研框架**能端對端涵蓋「量子相干 EEG 解碼」之完整 pipeline。Step 0 已明確指出此點。本 Step 採「**多框架組合 + 自製 Domain 層**」策略。

---

## 一、Framework Survey（框架調查）

### 1.1 為何 Survey？

依 `/implement architect` 原則，應先 Survey 既有框架再決定是否自製。本領域因跨足「量子動力學數值解 × 神經訊號處理 × 低溫硬體驅動 × 3D 視覺化」，**單一框架不存在**，但**各子問題皆有成熟的開源元件**可重用。Survey 目標：找出每個子能力的最佳元件，並判定哪些必須自製。

### 1.2 子能力 ↔ 候選框架

#### A) Quantum Dynamics / Floquet 數學（服務 Story 2 `[[P_floquet_bloch]]`）

| # | 框架 | 版本 | 涵蓋能力 | 缺口 |
|---|------|------|----------|------|
| 1 | **QuTiP**（Quantum Toolbox in Python）| 5.x | Floquet modes、`fmmesolve` (Floquet-Markov)、HEOM (非馬可夫)、TCL projection | 非「Floquet-Bloch」原生（Bloch 部分需自製耦合層）；非為 4096-channel EEG 規模最佳化 |
| 2 | EBAPy | n/a | EEG 應用分析框架 | **不**支援 Floquet/量子相干 |
| 3 | Quantum Multimodal Contrastive Learning（QMCL）| arXiv 2024 | 量子編碼器 for EEG decoding | 為對比學習方法，非 Floquet-Bloch 分解；研究原型 |

**結論**：選 **QuTiP 5.x** 作為量子動力學基礎，**Floquet-Bloch 耦合 + 非馬可夫 decoherence 算子矩陣輸出**需在 Domain 層自製（QuTiP 提供原語）。

#### B) SQUID-EEG 硬體擷取（服務 Story 1 `[[P_cryo_driver]]`）

| # | 框架 | 版本 | 涵蓋能力 | 缺口 |
|---|------|------|----------|------|
| 1 | **OpenSQUID**（SourceForge）| n/a | SQUID readout 電子學控制（Star Cryoelectronics PCI-1000 + PFL-100/102 FLL）| 非 4096-channel；非為連續 1 kHz EEG 設計；硬體型號可能不符 |
| 2 | Mushu | n/a | 通用 BCI 訊號擷取（Python） | 非 SQUID-specific；非 cryogenic |
| 3 | OpenBCI Framework | 2023 | 通用 EEG 擷取 | 非 SQUID；非 cryogenic |
| 4 | mne-lsl | latest | 即時訊號 streaming with MNE | 非 driver 層；上游需有訊號源 |

**結論**：`[[P_cryo_driver]]` **必須自製**（Step 0 已指出）。但可借鏡 OpenSQUID 的 Python 控制模式，並在 Adapter 層以 mne-lsl 風格的 buffer/stream 介面與下游解耦。

#### C) EEG 資料容器與 3D 視覺化（服務 Story 3 `[[P_q_coherence]]`）

| # | 框架 | 版本 | 涵蓋能力 | 缺口 |
|---|------|------|----------|------|
| 1 | **MNE-Python** | 1.11+ | EEG `Raw`/`Epochs` 容器、`mne.viz.Brain` 3D 渲染、3D electrode location、HDF5/FIF I/O | 不含量子相干資料模型；channel 數雖支援高密度但 4096-ch 為極端 |
| 2 | EEG-Pype | 2026 | MNE 之 GUI pipeline（rest-state） | 含上層應用，過度封裝 |
| 3 | Neuro-3D | arXiv 2024 | 3D visual decoding from EEG | 研究原型，非通用 viz |

**結論**：選 **MNE-Python 1.11+** 作為 EEG 資料容器與 3D viz 基礎；輸出 `[[P_q_coherence]]` 之 4096×4096 complex matrix 需先 reduce 為 channel-level coherence 再餵入 `mne.viz.Brain`。

### 1.3 主框架（Primary Framework）抉擇

**沒有單一 primary framework**。因此採「**Domain 層自製，三個 Adapter 對接三個外部框架**」之多框架組合策略：

- 量子動力學 Adapter → QuTiP
- 硬體 Adapter → 自製 cryogenic driver（無上游可重用）
- 視覺化 Adapter → MNE-Python

Domain / Application 層**完全不依賴**任一外部框架（依賴法則守護核心）。

---

## 二、Onion / Clean Architecture 4 層映射

```
┌────────────────────────────────────────────────────────────────┐
│ Frameworks & Drivers Layer（最外層）                            │
│  - QuTiP 5.x（量子動力學數值）                                  │
│  - 自製 cryogenic SQUID driver（C/Rust + Python ctypes binding） │
│  - MNE-Python 1.11+ (Raw / mne.viz.Brain)                       │
│  - HDF5 / Zarr 儲存                                             │
├────────────────────────────────────────────────────────────────┤
│ Interface Adapters Layer                                        │
│  - SquidAcquisitionAdapter   (port: ISignalSource)              │
│  - QuTiPFloquetAdapter       (port: IFloquetSolver)             │
│  - MneBrainVizAdapter        (port: ICoherenceRenderer)         │
│  - Hdf5SignalRepository      (port: ISignalRepository)          │
├────────────────────────────────────────────────────────────────┤
│ Application / Use Case Layer                                    │
│  - AcquireSignalUseCase        (Story 1)                        │
│  - DecomposeFloquetBlochUseCase (Story 2)                       │
│  - RenderCoherenceMapUseCase   (Story 3)                        │
├────────────────────────────────────────────────────────────────┤
│ Domain Layer（最內層；純數學、無外部依賴）                       │
│  - Entity:  Signal4096Channel, QuantumState, DecoherenceOperator│
│  - Entity:  FloquetBlochDecomposition, QCoherenceField          │
│  - VO:      ChannelId, SampleTimestamp, FrobeniusNorm           │
│  - Service: FloquetBlochMath (純函數；定義數學語意)              │
│  - Port:    ISignalSource, IFloquetSolver, ICoherenceRenderer,  │
│             ISignalRepository                                    │
└────────────────────────────────────────────────────────────────┘
        依賴方向：外層 → 內層（單向，依賴法則）
```

### 2.1 各層詳細

#### Domain Layer（最內，純數學）
- **Entity**：`Signal4096Channel`（4096 × float32 + timestamp）、`QuantumState`、`DecoherenceOperator`（4096×4096 complex matrix + Frobenius norm 不變式）、`FloquetBlochDecomposition`、`QCoherenceField`。
- **Value Object**：`ChannelId`、`SampleTimestamp`、`FrobeniusNorm`。
- **Domain Service**：`FloquetBlochMath`（純函數，定義 Floquet-Bloch 之數學語意；不呼叫 QuTiP）。
- **Port (Interface)**：`ISignalSource`（拉訊號）、`IFloquetSolver`（執行分解；具體實作可換）、`ICoherenceRenderer`、`ISignalRepository`。
- **不依賴**：QuTiP、MNE、driver、檔案系統、numpy 以外的任何外部庫（numpy 視為「數學基礎」，可商榷）。

#### Application Layer（Use Case 協調）
- `AcquireSignalUseCase`：以 `ISignalSource` + `ISignalRepository` 完成 Story 1 之擷取 + 落地（1 kHz、< 5 ms latency 之非功能需求由 Adapter 實作層保證）。
- `DecomposeFloquetBlochUseCase`：以 `ISignalRepository` 取資料 → 委派 `IFloquetSolver` → 驗 `FrobeniusNorm` 差 < 1e-3（Story 2 驗收條件）。
- `RenderCoherenceMapUseCase`：以 decomposition 輸出 → 委派 `ICoherenceRenderer` → 輸出 3D HTML（Story 3）。
- **不依賴**：QuTiP / MNE / driver。只依賴 Domain Port。

#### Interface Adapters Layer
- `SquidAcquisitionAdapter`：實作 `ISignalSource`，呼叫自製 cryogenic driver（透過 ctypes/cffi binding）。
- `QuTiPFloquetAdapter`：實作 `IFloquetSolver`，內部呼叫 `qutip.floquet.fmmesolve` / HEOM；負責把 Domain `Signal4096Channel` 轉換為 QuTiP `Qobj`，把 QuTiP 結果轉回 Domain `DecoherenceOperator`。
- `MneBrainVizAdapter`：實作 `ICoherenceRenderer`，把 `QCoherenceField` reduce 為 channel-level 統計後以 `mne.viz.Brain` 輸出 3D HTML。
- `Hdf5SignalRepository`：實作 `ISignalRepository`，HDF5/Zarr 落地。

#### Frameworks & Drivers Layer
- 外部具體技術：QuTiP 5.x、自製 cryogenic driver、MNE-Python 1.11+、HDF5/Zarr、Python 3.12 執行環境。

---

## 三、依賴法則檢查（Dependency Rule Check）

| # | 檢查項目 | 結果 |
|---|----------|------|
| 1 | Domain 層是否 import QuTiP？ | NO（QuTiP 只在 Adapter） |
| 2 | Domain 層是否 import mne？ | NO |
| 3 | Domain 層是否 import driver binding？ | NO |
| 4 | Application 層是否直接 import QuTiP/mne/driver？ | NO（透過 Port） |
| 5 | Adapter 層是否依賴 Application 之內部實作？ | NO（只依賴 Port） |
| 6 | Frameworks 層是否反向依賴 Domain？ | NO（單向） |
| 7 | numpy 出現在 Domain？ | YES（視為數學基礎；如要嚴格純粹可包一層 VO） |
| 8 | Story 1 之「< 5 ms latency」非功能需求是否洩漏到 Domain？ | NO（由 Adapter + driver 層保證） |

**結論**：依賴法則**符合**。唯一爭議點為 numpy 是否算「外部框架」；本架構視 numpy 為基礎運算原語（如同 Python 標準庫），允許出現在 Domain。

---

## 四、Unplug Test（拔除插頭測試）

**問題**：若把所有外部框架拔除，Domain + Application 層是否仍可被理解、單獨單測、語意完整？

| 拔除項目 | Domain 層仍 OK？ | Application 層仍 OK？ | 說明 |
|----------|------------------|----------------------|------|
| QuTiP | ✓ | ✓ | `IFloquetSolver` 可注入 FakeSolver（回傳 ground-truth matrix） |
| cryogenic driver | ✓ | ✓ | `ISignalSource` 可注入 FakeSource（讀取錄好的 HDF5）|
| MNE-Python | ✓ | ✓ | `ICoherenceRenderer` 可注入 NoOpRenderer 或輸出靜態圖 |
| HDF5/Zarr | ✓ | ✓ | `ISignalRepository` 可注入 In-Memory 版本 |
| 全部同時拔除 | ✓ | ✓ | Domain 為純數學（Floquet-Bloch 語意）；Application 為純流程，皆可在 CPU + numpy 環境中 unit test |

**結論**：**通過**。Domain + Application 可在無任何硬體、無 QuTiP、無 MNE 的情況下完整單測——這正是本架構面對「冷領域 + 自製驅動」之最大價值：**先把數學寫對，再對接物理**。

---

## 五、冷領域處置策略總結

1. **承認沒有單一框架**：誠實面對 Step 0 「無既有 ML 框架可借」之判定，**不**虛構整合框架。
2. **拆解為三個子問題**：量子動力學 / 硬體擷取 / 視覺化，每個子問題映射到一個成熟元件或一個自製模組。
3. **Domain 層自製**：Floquet-Bloch 語意 + 非馬可夫 decoherence 算子之「業務含意」由本團隊定義；數值解委派 QuTiP。
4. **Port-Adapter 隔離**：每個外部依賴都先抽 Port，Domain 永遠不直接 import 外部框架，未來換框架（例如 QuTiP → 自製 GPU Floquet solver）成本可控。
5. **Hardware-in-loop 測試延後**：依 DevOps Seed，Domain + Math 模組可純單測；driver 之 HIL 測試在 Story 1 sprint 中與物理實驗室同步。

---

## 六、下游連結

- **Step 3（DDD 模型）**：本 Step 之 4 層架構 + Port 清單為 Step 3 之 Bounded Context refine 之輸入。Step 0 DDD Seed 給的 2 個 BC（Sensor I/O / Decomposition Math）對應本 Step 之 `SquidAcquisitionAdapter` + Domain（FloquetBlochMath）；視覺化或可獨立為第 3 個 BC，留待 Step 3 決定。
- **Step 5（DevOps Strategy）**：本 Step 之 Unplug Test 結論「Domain + App 可純 CPU 單測」直接對應 Step 0 DevOps Seed「數學模組可純單測；driver 須 HIL」。
- **Step 6（Sprint Plan）**：3 個 Adapter ↔ 3 個 Story ↔ 3 個 sprint 對齊 Step 0 Agile Seed。

---

## 七、待解風險（Open Risks）

1. **QuTiP 規模性**：QuTiP 為通用量子工具，未必對 4096×4096 Hilbert space + 1 kHz 連續解算最佳化。需在 Story 2 早期做 spike 驗證；若不夠快，`IFloquetSolver` 可換 GPU 自製實作（架構不變）。
2. **Floquet-Bloch 數學定義缺 reference impl**：Step 0 已標示。`FloquetBlochMath` Domain Service 之正確性需數值對拍（Story 2 驗收 < 1e-3），對拍 ground truth 須由 Knowledge 卡 `[[P_floquet_bloch]]` 提供或由數學家手算 small case。
3. **Cryogenic driver 進度**：自製、INVEST E=2，為整條鏈最大未知；架構上以 `ISignalSource` 隔離可讓上層先用錄製資料推進。
4. **numpy in Domain**：若日後要極致純粹，可再包一層 VO；目前接受。
