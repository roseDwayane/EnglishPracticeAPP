# Onion Bootstrap — 第一個 sprint 怎麼把洋蔥骨架定型（Frame 定型）

> 本檔教 **HOW TO** 用 `step2_architecture_layers.md` + `step2_dependency_check.md` 搭出 Onion 架構骨架，
> 不複製、也不假設任何專案的 layer 名、module 路徑或具體類別。所有真實命名都在執行當下**從 step2 讀**（晚綁定）。
> 「從 step2 讀出什麼」的細節見 `references/reading-the-spec.md` §4;本檔只負責「讀完之後怎麼把 Frame 搭起來」。
>
> **最高原則:spec 與本指南衝突時,以 spec 為準(spec wins)。** 本指南描述格式與搭法;real values 永遠在 spec 裡。
> 凡是要引用「某個具體的層/檔/類別」,一律用佔位符表示它的**來源**,不寫死字面值:
> `〈Domain layer files from step2〉`、`〈Application module from step2〉`、`〈Adapters module from step2〉`、
> `〈Frameworks impl from step2〉`、`〈framework from step2_framework_survey〉`、`〈high-risk import point from step2_dependency_check〉`。

---

## 0. 兩個來源 + 一條鐵則

| 來源 | 你從它讀出什麼 |
|---|---|
| `step2_architecture_layers.md` | 四層的**真實 module/package 命名**、各層「可 import / 嚴禁 import」清單、Conflict Points 及落層解法 |
| `step2_dependency_check.md` | 依賴法則檢查表、**高風險 import 點**(數量在 session JSON 的 `step2_dependency_high_risk_points`)、Unplug Test |

**Onion 依賴鐵則(貫穿全檔):外層 → 內層;最內層(Domain)零外部 / 零第三方 import。**
箭頭只能由外指內;任何內層反向 import 外層 = 違反鐵則,Frame 直接判 fail。

> 輸出根:本 sprint 的程式碼全部寫到 `40_SourceCode/<session>/`,其中 `<session>` **鏡射** `30_Implement/<session>` 目錄名(同名)。
> session 定位流程見 `references/reading-the-spec.md` §1。

---

## 1. 從 step2 推導目錄樹(不發明任何名字)

Frame 定型的目錄樹由 `step2_architecture_layers.md` 的**四層映射表**逐列翻出來——**層名與 module 路徑一律抄 spec 真實命名,
嚴禁自創通名**(別寫死 `processor.py`/`service.py` 這種發明的檔名;spec 寫什麼就建什麼)。

四層由內到外的角色與**該建到的程度**(通名 → 你到 step2 換成真實路徑):

```
40_SourceCode/<session>/
  〈Domain layer files from step2〉      # Entities/契約層:只放抽象 base + dataclass/Protocol;零第三方 import
                                          #   → 每個 base 是 abc.ABC + signature;資料 port 用 array-like Protocol 宣告
  〈Application module from step2〉       # UseCases:組合 Domain 契約完成編排;只認 Domain 介面,不認任何具體框架
                                          #   → composition / 依賴反轉在這裡做(builder/registry/runner 之類,名字照 spec)
  〈Adapters module from step2〉          # InterfaceAdapters:防腐層 + 對外 facade;可 import 外部框架,但不得反向 import 內層
  〈Frameworks impl from step2〉          # Drivers:最外圈、最易變動的具體 impl;繼承 Domain base、自我註冊
```

S1 只需把**每一層的骨架檔建到「可 import + 介面 signature 齊」的程度**——Domain 的 base 全列出抽象方法 signature,
外層先放最小可載入的殼。**具體業務邏輯不在 Frame 定型階段寫**(那是後續 sprint 的開發者帽工作)。

> 每層該建哪些檔、檔內該有哪些 signature,全部對照 step2 的「各層詳細」清單;Conflict Points 的落層解法照 spec 走,不自創配對。

---

## 2. 各層可 / 禁 import(依賴法則,GENERIC)

下表是**通用模式**;每層**真實**的可/禁清單仍以 `step2_architecture_layers.md` 各層詳細為準(spec wins)。

| 層 | 可以 import | 嚴禁 import |
|---|---|---|
| **Domain**(內層) | 標準庫 + `dataclasses` + `typing` + `abc` 而已;陣列型資料以 **array-like Protocol** 宣告,**不綁任何具體 tensor / 第三方型別** | 任何第三方框架(`〈framework from step2_framework_survey〉` 及其生態)、任何 Application / Adapters / Frameworks module、任何具體 `〈Frameworks impl from step2〉` |
| **Application** | **只認 Domain 的介面/契約**(`〈Domain layer files from step2〉`) + 同層的編排件 | 對外 facade(更外圈)、具體 adapter 類別、具體 `〈Frameworks impl from step2〉`(具體選哪個 impl 由 recipe/config 在本層組合,不硬編) |
| **Adapters** | Domain 介面 + Application 介面 + 外部框架(`〈framework from step2_framework_survey〉`) | **反向**:內層(Domain/資料 port)不得反向 import adapter——嚴禁 outer→inner 的反向依賴 |
| **Frameworks** | Domain base(impl 繼承用) + 自我註冊機制 + 具體框架(`〈framework from step2_framework_survey〉`) | **impl 之間不可互相硬依賴**;跨 impl 的組合由 Application 的 builder/recipe 完成,不在 impl 內彼此 import |

> 一句話記:**Domain 純抽象、Application 只認契約、Adapters 單向往內、Frameworks 各自獨立由 Application 組合。**

---

## 3. `.importlinter`:把高風險 import 點翻成 layered / forbidden 契約

`step2_dependency_check.md` 會點名數個**最容易違規的 import 位置**(高風險 import 點,數量見 session JSON 的
`step2_dependency_high_risk_points`)。Frame 定型時這些點 **100% 要寫進 `.importlinter`**——它們是最先會破洞的地方。

### 3.1 兩種契約

- **layered contract**:用 §1 的真實層名,由外到內排好。import-linter 會自動禁止內層反向依賴 → 守住 Onion 鐵則。
- **forbidden contract**:把每個高風險 import 點 + 各層「嚴禁 import」清單,寫成明確的「A 不得 import B」規則。

### 3.2 高風險點的三個 GENERIC 樣式(這些是**樣式**,實際點來自 spec)

下面是最常見的三類違規樣式,幫你**辨認** spec 點出的點屬於哪一類、該寫成什麼形狀的 forbidden 規則。
**具體是哪個檔、哪個型別、哪個 module,一律從 `step2_dependency_check.md` 讀,不照搬本檔的舉例。**

| 樣式 | 違規長相 | 正確做法(寫進 forbidden 契約) |
|---|---|---|
| **A. 抽象 base 偷繼承框架 base class** | Domain 的抽象 base 直接繼承某框架的 base class(圖方便) → 整個 Domain 被該框架污染,換框架全改 | base 保持 `abc.ABC` + signature;框架繼承**推到具體 impl**(例如 `class XxxImpl(FrameworkBase, 〈Domain base〉)`)。forbidden:Domain base 檔不得 import 該框架 |
| **B. Domain 資料 port 綁了具體 tensor / 第三方型別** | Domain 的資料 dataclass `import` 了某框架的 tensor 型別 → 資料 port 失去框架中立 | 資料欄位以 **array-like Protocol** 宣告,不 import 具體型別。forbidden:資料 port 檔不得 import 任何第三方型別 |
| **C. 資料 adapter 反向認識內圈 / 外圈 facade** | data adapter `import` 了內層 model package 或對外 facade → 形成 outer↔inner 雙向耦合 | adapter 只實作 Domain 的資料 port 介面,不認 model 內圈也不認 facade(facade 依賴 plugin,plugin 不依賴 facade)。forbidden:adapter module 不得 import 內層 model package / 外層 facade |

> 若 step2 點出的某高風險點不屬上述三類,照 spec 的描述直接寫成 forbidden 規則即可——**樣式是輔助辨認,清單以 spec 為準**。

### 3.3 收口

Frame 定型完成時 `import-linter` 必須 **0 violations**,且**每個**高風險 import 點都已落在某條 contract 內(沒有漏管的點)。
任一違規即 fail——這對應 `references/reading-the-spec.md` §3.1 的 dependency-rule DoD。

---

## 4. repo 根層協作合約骨架(同步建立)

Frame 定型不只建 src,還要把**協作護欄**一次立好(這些檔在 repo 根、不在 `40_SourceCode/<session>/` 內)。帽子歸屬見 `references/hat-rules.md`。

| 路徑 | 是什麼 | 帽子 |
|---|---|---|
| `features/` | 每張需求卡 `F00X/`:`story.md` + `acceptance.feature` + `done.md` | 需求人 Y(殼可先空建) |
| `domain-glossary.md` | **合約 1**:需求人名詞 ↔ Domain class 名的對照 | 架構人 X / 需求人 Y |
| `api-contracts/` | **合約 3**:對外 schema(OpenAPI/JSON schema 等) + 依賴法則規格 | 架構人 X |
| `docs/adr/` | 架構決策紀錄(Architecture Decision Records) | 架構人 X |
| `.importlinter` | §3 的 layered + forbidden 契約 | 架構人 X |

> 三合約守恆(glossary ↔ Domain class ↔ api schema)由 skill 隨附的 `scripts/check_contracts.py` 跨檢——
> Frame 定型時三者要對得齊,後續 sprint 才有基準可比。

---

## 5. Frame DoD(Frame 定型完成判準)

Frame 定型用**既有 gate**收口,不另造工具(對照 `references/reading-the-spec.md` §3)。四道閘全綠才算定型:

1. **Domain 純度**:`〈Domain layer files from step2〉` 全部**可 import**,且過 Domain 純度測試——**零 mock、毫秒級**(full suite 子秒級跑完)。
   抽象 base 只靠 stdlib + `abc`/`typing`/`dataclasses` 就能載入 = 證明內層真的零外部依賴。
2. **依賴法則**:`import-linter` **0 violations**,§3 每個高風險 import 點都已納入 contract。
3. **Unplug Test 通過**(分層是否真乾淨的反向驗證,推演三拔):
   - **拔資料來源** → 換上同一資料 port 的 in-memory fake adapter,Domain test 照跑 → Domain **0 改**。
   - **拔 CLI / 入口** → 另一個入口(facade / 另一支 CLI)呼叫**同一組 Application use-case** → Application / Domain **0 改**。
   - **拔框架**(`〈framework from step2_framework_survey〉` 換成另一套) → Domain **0 改**(前提:base 不繼承框架 base class)、
     Application 局部改(編排)、Frameworks 全改(但對應 spec.md 不變,重跑生成重生 impl)。
4. **三合約對齊**:`scripts/check_contracts.py` 過——glossary ↔ Domain class ↔ api schema 一致。

---

## 6. 收尾鐵則

1. **這是 critical path 的根。** Frame 定型是依賴鏈最上游的節點——設計錯了後面全回頭。先把它穩住,再開後面任何 sprint。
2. **全程戴架構人帽子(X),純人寫——不走 AI 生成。** 抽象契約/分層/`.importlinter` 是架構人的領域;
   骨架 base 的 signature 由人定,不交給 codegen(codegen 是後續開發者帽寫具體 impl 才用)。詳見 `references/hat-rules.md`。
3. **本指南給搭法,spec 給內容。** 任何具體層名 / 檔名 / 高風險點,永遠現查 step2,不寫死、不憑記憶。
4. **查不到就停。** step2 兩份檔裡找不到答案 → 不自行發明,停下來問人。
