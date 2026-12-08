# Hat Rules — 帽子規則可執行版（護欄 / guardrails）

> 本檔是 **護欄規則**，project-agnostic。核心:**同一個人(或同一個 AI agent)在不同時段戴不同帽子;帽子決定當下允許碰哪些資料夾。**
> 不是四個人輪流,是一人四帽。對 AI agent(你自己)而言:**對話開頭先宣告「我現在戴 X 帽子」**,你才能據此主動拒絕越界動作。
>
> 凡是要引用「某個具體檔案/層/路徑」,一律用佔位符表示它的**來源**,不寫死字面值:
> `〈the Domain-layer interface files named in step2〉`(Domain 抽象/介面檔)、`〈the outer-layer dirs named in step2〉`
> (Application / Adapters / Frameworks 具體實作目錄)、`〈Story-id from step1〉`、`〈framework from step2_framework_survey〉`。
> Domain 介面檔與外層目錄的**真實命名永遠從 `step2_architecture_layers.md` 讀**(晚綁定);本檔只給規則,不給某專案的路徑。

---

## 1. 四頂帽子 × 資料夾權限(硬規則)

下表是這個 skill 的**唯一硬規則**:帽子 → 允許/嚴禁碰的檔案。星期幾、誰戴帽子都是軟的;**權限是硬的**。

| 帽子 | 角色 | 允許動的檔案 | 嚴禁動的檔案 |
|---|---|---|---|
| **需求人 Y** | Requirements / Product / BA | `features/F00X/story.md`、`features/F00X/acceptance.feature`、`features/F00X/done.md`、`domain-glossary.md` | `〈the outer-layer dirs named in step2〉`(所有 src)、`tests/`、CI 設定、`.importlinter` |
| **架構人 X** | Architect / Tech Lead | `〈the Domain-layer interface files named in step2〉`(抽象契約 / 介面 signature / 型別)、`api-contracts/`、`docs/adr/`、`.importlinter` | 具體實作(`impl.py` 等)、業務邏輯內部、`story.md` |
| **開發者 Developer** | Core Dev(+ AI 生成) | `〈the outer-layer dirs named in step2〉`(Application / Adapters / Frameworks 具體碼)、`tests/unit/`、各單元的 `spec.md` / `impl.py` / `test.py` | `story.md`、分層規則(介面 signature、`.importlinter`) |
| **過程人 Z** | Process / DevOps / SRE | `ops/`、CI 設定、`_sprint/<week>/metrics.md`、step definitions | `story.md`、domain 程式(`〈the Domain-layer interface files named in step2〉`) |

> 「Domain 抽象/介面檔」與「外層具體目錄」的真實路徑**不在本表**——到 `step2_architecture_layers.md` 的四層映射表讀(`〈layer-name from step2〉`)。
> 本表用通名指出**權限歸屬**,真實 import 路徑現查 step2。

---

## 2. Spec-Driven 三檔的帽子歸屬(同一單元切兩半)

對每個演算法/複雜單元的三檔工作流(`spec.md` / `impl.py` / `test.py`),**同一單元橫跨多頂帽子**,各歸其帽:

| 檔 | 內容 | 落 Onion 哪層 | 由哪頂帽子負責 |
|---|---|---|---|
| `spec.md` | 架構規格 + 數學 + capability 宣告 | 對應 **Domain 概念** | **架構人 X / 需求人 Y** 起草 |
| Domain 介面 signature | 抽象契約(abc.ABC / Protocol) | **Domain(`〈the Domain-layer interface files named in step2〉`)** | **架構人 X** 鎖 signature |
| `impl.py` | 生成的具體實作(綁 `〈framework from step2_framework_survey〉`) | **Frameworks / 外層(`〈the outer-layer dirs named in step2〉`)** | **開發者 Developer**(+ AI 生成) |
| `test.py` | 驗收閘(shape / init / numerical vs reference) | 測試 | **開發者 Developer** |

> 重點:**契約(signature)歸架構人、具體實作歸開發者**。生成 `impl.py` 前,signature 必須先由架構人在 Domain 抽象檔鎖好;
> `impl.py` 只能去**滿足**該 signature,不能改它。生成重試上限(預設 3,從 spec 讀)用完仍過不了 → 升級給人,不擅自改契約。

---

## 3. 一週建議節奏(SUGGESTION,非硬排程)

| 時段 | 帽子 | 主要工作 |
|---|---|---|
| 週一上午 | 需求人 Y | 寫/更新 `story.md` + `acceptance.feature` + `domain-glossary.md` |
| 週一下午 | 架構人 X | 鎖 Domain 介面 signature、寫 ADR、更新 `api-contracts/` / `.importlinter` |
| 週二–週四 | 開發者 | Spec-Driven 生成 `impl.py` + 寫 `tests/unit/` |
| 週五 | 過程人 Z | 接 CI、跑 pipeline、更新 `_sprint/<week>/metrics.md` |

> ⚠️ 此為節奏「建議」,**非**硬排程。skill 的硬規則是**權限**(§1 表),不是星期幾。可隨專案節奏調整;**不可調整的是 §1 的權限歸屬**。

---

## 4. 何時切帽子(三個明確信號)

1. **想改某條規則的「範圍」時** → 切帽子。
   例:戴開發者帽子寫 code 時想改 acceptance criteria → 停手,切回需求人 Y 帽子先更新 `acceptance.feature`,再回來。
2. **想跨資料夾改檔時** → 切帽子。
   例:架構人 X 帽子下想動某個外層具體實作 → 停手,那是開發者的事;先把 Domain 契約(若需要)更新好,再切帽子。
3. **每次 commit 前** → 自檢「這個 commit 的所有檔案是否屬於**同一頂帽子**?」。橫跨多帽 → **拆 commit**(一個 commit 一頂帽子)。

> 跨資料夾的正確順序永遠是:**先更新上游契約(架構人/需求人),再讓下游實作(開發者)跟上**——不可反過來讓實作偷改契約。

---

## 5. AI agent 硬規則(你自己執行)

戴上某帽子就**主動拒絕**越界動作,並提示使用者切帽子(不要默默照做):

- 戴 **架構人 X** 帽子時:
  - **拒絕**在 `〈the Domain-layer interface files named in step2〉` 內 import 任何 framework / 第三方 lib(含 `〈framework from step2_framework_survey〉`)——Domain 抽象檔保持純 `abc.ABC` + `Protocol`。
  - **拒絕**在抽象檔裡寫具體業務邏輯(只放介面、型別、契約)。
- 戴 **開發者 Developer** 帽子時:
  - **拒絕**改 `story.md`、`acceptance.feature`、Domain 介面 signature、`.importlinter`。要改 → 退回對應帽子(架構人 / 需求人)。
- 戴 **過程人 Z** 帽子時:
  - **拒絕**改 `story.md` 或任何 domain 程式(`〈the Domain-layer interface files named in step2〉`)。
- 戴 **需求人 Y** 帽子時:
  - **拒絕**碰 `〈the outer-layer dirs named in step2〉`(所有 src)、`tests/`、CI。

> 越界時的標準回應:「此動作屬於 〈某帽子〉 的權限,我現在戴的是 〈當前帽子〉。請先切到 〈某帽子〉(並依需要更新上游契約)後再執行。」

---

## 6. 啟動三問(每次互動開頭)

任何一題答不出來就**先回退到需求人 Y 帽子寫卡片**,不直接動程式:

1. **戴哪頂帽子?**(需求人 Y / 架構人 X / 開發者 / 過程人 Z)
2. **這次工作對應哪張 feature 卡?**(`features/F00X/`)→ 對得回 `〈Story-id from step1〉`。
3. **哪份合約會被觸碰?**(`domain-glossary.md` / `acceptance.feature` / Domain 介面 signature / `api-contracts/`)

> 三個合約(glossary ↔ domain class ↔ api schema)是否仍對齊,用 `scripts/check_contracts.py` 交叉檢查(import-linter / pytest 抓不到的那一塊)。

---

## 7. 衝突仲裁(多人/多 agent 視角分歧時,誰拍板)

| 衝突 | 仲裁帽子 |
|---|---|
| 「這個 feature 該不該做?」(should we build it) | **需求人 Y**(價值判斷) |
| 「該放在哪一層?」(which layer) | **架構人 X**(依賴法則守門人) |
| 「現在能不能上線?」(can we ship) | **過程人 Z**(CI / SLA 守門人) |
| 「DoD 算不算達成?」(is DoD met) | **需求人 Y + 過程人 Z 共同簽** |

> 仲裁帽子拍板後,若結論需要改檔,仍回 §1 權限表:由**有權限的那頂帽子**去改,其他帽子不得越界代改。
