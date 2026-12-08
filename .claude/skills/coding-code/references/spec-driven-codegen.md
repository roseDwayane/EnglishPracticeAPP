# Spec-Driven Codegen — 三檔工作流（演算法 / 複雜單元的生成機制）

> 本檔描述一個 **可重用的生成機制**：用三個檔（`spec.md` / `impl.py` / `test.py`）把「規格」與「程式」綁在一起，
> 讓複雜 / 數值單元由規格驅動生成、由閘驗收、由 CI 鎖死漂移。它是 **HOW** 的機制描述，不是某個專案的單元——
> 不複製、也不假設任何專案的層名、單元名、reference 值、門檻。所有具體值都在執行當下 **從 spec 讀**（晚綁定）。
>
> **最高原則：spec 與本指南衝突時，以 spec 為準（spec wins）。** 本指南描述三檔的角色與生成迴圈；real values 永遠在 spec 裡。
> 凡是要引用「某個具體的東西」，一律用佔位符表示它的 **來源**，不寫死字面值：
> `〈layer-name from step2〉`、`〈DoD-id from step4〉`、`〈Story-id from step1〉`、`〈framework from step2_framework_survey〉`、
> `〈threshold from step4〉`、`〈shape from step1/step4〉`、`〈retry-cap from spec〉`、`〈reference value from spec〉`。
>
> 帽子歸屬細節見 `references/hat-rules.md` §2；DoD 種類 → 跑法見 `references/reading-the-spec.md` §3；Frame 怎麼搭見 `references/onion-bootstrap.md`。

---

## 0. 三檔是什麼 + 一條鐵則

對每個 **被 spec 標記為「演算法 / 數值，且有 reference 可比」** 的單元，建立三個檔，分屬不同 Onion 層、不同帽子：

| 檔 | 內容 | 落 Onion 哪層 | 帽子（owner）| 誰寫 |
|---|---|---|---|---|
| `spec.md` | 架構規格 + 數學 + capability 宣告（這個單元做什麼、輸入輸出形狀、要對齊哪個 reference）| 對應 **Domain 概念**（抽象意圖）| **架構人 X / 需求人 Y** | 人寫 / 你協助 |
| `impl.py` | 生成的具體實作（一個 model / module，綁 `〈framework from step2_framework_survey〉`）| **Frameworks / 外層（`〈layer-name from step2〉`）** | **開發者 Developer**（+ AI 生成）| 生成 |
| `test.py` | 驗收閘：shape / init / numerical 三類檢查，比對 reference | 測試 | **開發者 Developer** | 人寫 / 你協助 |

**鐵則：`spec.md` 是真相，`impl.py` 是它的可重生產物。** `impl.py` 只能去 **滿足** `spec.md` 與 Domain 介面 signature，
不能反過來改它們。任何「impl 想改規格 / 改契約」的衝動 → 停手，切回架構人 / 需求人帽子先改上游，再重生 `impl.py`。
這條鐵則讓「生成」變成可丟棄、可重來的步驟，而不是一次性、改不回去的手刻。

> `spec.md` 落 Domain「概念」≠ 落 Domain「程式碼」。真正鎖在 Domain 抽象檔（`〈the Domain-layer interface files named in step2〉`）的，
> 是這個單元要實作的 **介面 signature**——由架構人 X 鎖好；`impl.py` 繼承它、不改它（見 `references/hat-rules.md` §2、§5）。

---

## 1. 三檔各自的內容（GENERIC 模板，值全部來自 spec）

### 1.1 `spec.md`（人寫 / 你協助 — 對應 Domain 概念）

`spec.md` 是這個單元的 **規格契約**，給人讀也給生成器讀。至少要寫清楚：

- **意圖 / capability 宣告**：這個單元宣稱會什麼能力（對回 `〈Story-id from step1〉` 的某條 BDD scenario / capability）。
- **介面 signature**：輸入 / 輸出的型別與 **形狀**（`〈shape from step1/step4〉`），對齊架構人在 Domain 抽象檔鎖的 signature。
- **數學 / 演算法**：核心公式、不變量（invariants）、邊界條件——這是「演算法單元」之所以走三檔而非手刻的理由。
- **reference 來源**：要對齊的 golden 值（`.npy` / `.json` / golden file / 參考實作）放哪、容差語意是什麼（對回 `〈DoD-id from step4〉`）。
- **生成重試上限**：`〈retry-cap from spec〉`（預設 3）。逾次升級人工，寫在這裡讓生成迴圈讀得到。

> `spec.md` 由 **人主導**（架構人 / 需求人）。你可以協助起草，但 capability 宣告與 reference 來源屬規格決策，不由生成器自行發明。

### 1.2 `impl.py`（生成 — 落 Frameworks / 外層）

`impl.py` 是讀 `spec.md` 後生成的 **具體實作**：

- 繼承 Domain 抽象檔的 base / 介面（`class XxxImpl(〈framework base〉, 〈Domain base from step2〉)` 之類的多重繼承樣式，見 `references/onion-bootstrap.md` §3.2 樣式 A）。
- 綁 `〈framework from step2_framework_survey〉` 與其生態——具體框架只出現在這一層，**不可外洩進 Domain**。
- 是 **可重生的產物**：同一份 `spec.md` 重跑生成器應產出語意等價的 `impl.py`（這正是 §3 regen-diff 能鎖住的前提）。

### 1.3 `test.py`（人寫 / 你協助 — 驗收閘）

`test.py` 是這個單元的 **驗收閘**，用既有 `pytest` 跑，不另造工具。三類檢查（見 §4 對回 DoD）：

- **shape**：輸出張量 / 資料形狀 == `spec.md` 宣告的 `〈shape from step1/step4〉`。
- **init**：可正常初始化 / 載入；必要的不變量（參數量、可微、無 NaN、決定性 seed）成立。
- **numerical**：對齊 reference，誤差 < / 相似度 > `〈threshold from step4〉`（門檻一律從 step4 讀）。

> `test.py` 是 **生成迴圈的裁判**，不是事後補的測試。它必須在生成 `impl.py` **之前 / 同時** 就位（規格與閘先行），
> 否則「生成 → 驗收」就沒有客觀判準，會退化成人眼看順不順。

---

## 2. 生成迴圈（read spec → generate → test → retry，逾次升級人工）

這是三檔工作流的核心機制。值（reference、門檻、重試上限）全部來自 spec：

```
讀 spec.md（含介面 signature + 數學 + reference + 〈retry-cap from spec〉）
  │
  ├─► 生成 impl.py（滿足 Domain signature，綁 〈framework from step2〉）
  │
  ├─► 跑 test.py（pytest）：shape ∧ init ∧ numerical
  │       │
  │       ├─ 全綠 ──────────► 收口：commit spec.md + impl.py + test.py（同屬開發者帽，見 hat-rules §2）
  │       │
  │       └─ 任一紅 ─► attempt += 1
  │                     ├─ attempt ≤ 〈retry-cap from spec〉 → 把 test 失敗訊息回灌生成器，重生 impl.py（回到上一步）
  │                     └─ attempt > 〈retry-cap from spec〉 → 停！升級人工（見下）
  └─
```

### 規則

1. **`spec.md` 不變、只重生 `impl.py`。** 重試 = 重生實作去過閘，**不准** 改 `spec.md` / Domain signature / `test.py` 的判準來「讓它過」。
   要改規格 / 容差 → 那是規格決策，停下、切架構人 / 需求人帽子改 `spec.md`，再重置重試計數。
2. **重試上限從 spec 讀**（`〈retry-cap from spec〉`，預設 3）。**不要默默無限重試**——逾次就是訊號：規格不清、reference 有誤、或這個單元根本不該自動生成。
3. **逾次升級人工**：把「試了幾次、每次 `test.py` 哪條紅、誤差多少 vs `〈threshold from step4〉`」整理給人，請人判斷是改 `spec.md`、換 reference、還是改走手刻（§5）。**不要擅自放寬門檻或改契約收場。**
4. **失敗訊息要回灌**：每次重生前，把 `test.py` 的具體失敗（哪個 shape 不符、哪個數值超容差）餵回生成步驟，讓下一次有資訊可修，而不是盲擲。

> 升級人工 ≠ 失敗。它是 **護欄**：把「生成器搞不定」這件事顯式化，交回有權改規格的帽子，而不是讓生成器偷改規格自我了結。

---

## 3. regen-diff / 漂移（CI 把 spec ↔ impl 鎖死）

一旦某個生成單元 commit 進 repo，`spec.md` 與 `impl.py` 之間就有了「應一致」的關係。CI 用 **regen-diff** 守住它：

```
CI step（generated-code --check 之類的既有 gate）：
  對每個已 commit 的生成單元：
    用當前 spec.md 重新生成 → 與 repo 內已 commit 的 impl.py 做 diff
    diff = 0  → 退出碼 0（spec 與 impl 仍鎖在一起）
    diff ≠ 0  → 退出碼 ≠ 0，列出漂移的檔（FAIL）
```

漂移（drift）的兩種來源都被這道閘擋下：

- **有人手改了 `impl.py` 卻沒回改 `spec.md`** → 重生結果回不到手改版 → diff ≠ 0 → fail。逼你把改動上推到 `spec.md`（規格才是真相）。
- **`spec.md` 改了卻沒重生 `impl.py`** → 舊 impl 與新 spec 不符 → diff ≠ 0 → fail。逼你重跑 §2 生成迴圈把 impl 跟上。

效果：**生成單元只有一個真相（`spec.md`），`impl.py` 永遠是它的當前產物。** 這對應
`references/reading-the-spec.md` §3.1 的 **regen-drift DoD**（`〈DoD-id from step4〉`）；工具用 spec 已規劃的既有 regen gate，**不重造**。

> 注意：regen-diff 要求生成 **可重現**（同 spec → 同 impl）。若生成器本身不決定性，需在 spec / 生成設定固定 seed 與版本，
> 否則 diff 會因隨機性誤報——這屬 `〈framework from step2〉` / 生成器設定，照 spec 走。

---

## 4. `test.py` 三類 → DoD 種類（對回 step4）

`test.py` 的三類檢查不是憑空訂的，每類對回 `step4_sdlc_dod.md` 的一種 DoD（門檻一律從 step4 讀，不在這裡）：

| `test.py` 類別 | 驗什麼 | 對應 DoD 種類（step4）| 跑法（既有 gate）|
|---|---|---|---|
| **shape** | 輸出形狀 == `spec.md` 宣告的 `〈shape from step1/step4〉` | **shape DoD** | `pytest` shape 斷言 |
| **init** | 可初始化 / 載入；不變量成立；coverage 達標 | **init / coverage DoD** | `pytest`（必要時 `--cov=〈path from step2〉` ≥ `〈threshold from step4〉`）|
| **numerical** | 對齊 reference，誤差 < / 相似度 > `〈threshold from step4〉` | **numerical-tolerance DoD** | `pytest` 數值斷言（vs `〈reference value from spec〉`，容差內）|

外加一條 **跨單元** 的閘（不在單一 `test.py` 內，由 CI 跑）：

| 閘 | 驗什麼 | 對應 DoD 種類 | 跑法 |
|---|---|---|---|
| **regen-diff** | 已 commit 生成碼重生 diff = 0 | **regen-drift DoD** | `generated-code --check`（退出碼；見 §3）|

> 數值對齊的硬規矩：對不齊（超容差）的項目要 **100% 標記並排除**，不可悄悄忽略（見 `references/reading-the-spec.md` §3.2）。
> reference 由 `spec.md` 指定；test 比對它，**不是** test 自己生 reference 來自我比對。

---

## 5. 何時走三檔 vs 何時手刻（判別準則）

不是每個檔都該走三檔工作流。**三檔是給「演算法 / 數值且有 reference 可比」的單元用的高成本機制**，給膠水碼用會過度工程。

| 用三檔工作流（spec.md / impl.py / test.py + regen-diff）| 用普通手刻（一般 unit test，無生成 / 無 regen-diff）|
|---|---|
| spec 把它標為 **演算法 / 數值** 單元 | **膠水 / adapter / 編排 / I/O** 類（Application / Adapters 的接線） |
| 有明確的 **reference 可對齊**（golden 值 / 參考實作） | 行為靠普通 example-based unit test 就能斷言清楚 |
| 規格複雜、值得讓「規格」與「實作」分離且鎖死 | 邏輯直接、改一處就一處，不需要 regen 機制保護 |
| 換框架時希望「規格不變、重生 impl」（見 onion-bootstrap §5 拔框架）| 換框架時手改即可，沒有重生需求 |

判別法：**問「這個單元有沒有一個我能拿來逐數字對齊的 reference？且它的規格複雜到值得跟實作分家？」**
兩個都 yes → 走三檔；其中之一 no → 手刻 + 普通 unit test 就好。

> 邊界判斷不確定時，看 spec：`step1` 的 capability 宣告 / `step4` 是否給了 numerical-tolerance DoD（有 reference + 容差）→ 強訊號該走三檔。
> spec 沒給 reference / 沒給容差的單元，硬套三檔只是徒增 regen 負擔——**手刻它**。

---

## 6. 收尾鐵則

1. **`spec.md` 是真相，`impl.py` 是產物，`test.py` 是裁判。** 三者衝突時改 `spec.md`（上游），不偷改 impl / 閘來蒙混。
2. **重試有上限、逾次升級人工。** 上限從 spec 讀（`〈retry-cap from spec〉`，預設 3）；**不默默無限重試**，搞不定就交回有權改規格的帽子。
3. **regen-diff 鎖死 spec ↔ impl。** 任何漂移（手改 impl 沒回改 spec、或改 spec 沒重生 impl）都 fail——用既有 regen gate，不重造。
4. **三類 test 對回 step4 的 DoD 種類**（shape / numerical-tolerance / init·coverage），門檻一律現查 `step4_sdlc_dod.md`，不寫死。
5. **三檔是給對的單元用的。** 演算法 / 數值 + 有 reference → 三檔；膠水 / adapter → 手刻 + 普通 unit test。別給膠水套三檔。
6. **本指南給機制，spec 給內容。** 任何 reference / 門檻 / 形狀 / 重試上限 / 框架，永遠現查 spec，不寫死、不憑記憶；查不到就停下來問人。
