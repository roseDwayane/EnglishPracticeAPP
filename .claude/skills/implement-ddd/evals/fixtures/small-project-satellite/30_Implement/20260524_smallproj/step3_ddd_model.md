# Step 3 — DDD Model（PDF Reading Notes Extractor）

> **推薦級別 (Recommended Level)**：**L0 — Sketch**
> **Bounded Context 數**：2
> **Aggregate Roots / Ubiquitous Language / Domain Events**：暫不產出（L0）

---

## Phase A — 級別推薦理由

### 決策算法輸入

| 訊號 | 數值 / 觀察 | 來源 |
|---|---|---|
| User Story 數 | 4 | `step1_user_stories.md` |
| Escalated Use Case 數 | 0 | （無 `step1_use_cases.md`） |
| 總工作單元 | 4 | total ≤ 5 → 命中 L0 區間 |
| 子領域數 | 1（純 PDF → markdown 抽取） | `step0_three_dim_decomposition.md` § 一 |
| 開發人數 | 1（單人） | `step0_implement_session.json` + Step 0 § 三 |
| 專案壽命 | 3 個月 | Step 0 § 三 |
| 外部系統整合 | 0（僅檔案系統 IO） | `step2_architecture_layers.md` |

### Evolution Triggers 掃描

依 `references/evolution_triggers.md` 逐條檢視 L0 → L1 升級訊號：

| Trigger | 是否觸發 | 證據 |
|---|---|---|
| T1.1 詞彙分歧 | ❌ | 4 個 story 對 PaperSection / FigureItem / ReadingNote 命名一致 |
| T1.2 跨 context 異動 | ❌ | 單一線性管線（抽取 → 組裝），無雙向異動 |
| T1.3 測試脆弱 | ❌ | 尚未進入實作；驗收條件以 5 篇 ground-truth PDF 即可驗證 |
| T1.4 團隊規模 ≥ 3 | ❌ | 單人開發 |
| T1.5 壽命 ≥ 6 月 | ❌ | 3 個月，且非長期可重現性需求 |

**結論**：無任何 advance trigger 觸發；story count = 4 落在 L0 區間（≤ 5），子領域單一、單人、短壽命。**確認推薦 L0**。

### 推薦的明確語句

> 本專案僅 4 個 user story、單人 3 個月、單一 PDF 抽取領域，且未觸發任何 L0 → L1 升級訊號。強行套用 Aggregate Root / Ubiquitous Language glossary / Domain Events 會造成過度工程（over-engineering）— 增加 Repository ABC、不變量規格與術語表的維護摩擦，而沒有實質風險規避收益。本步驟僅產出 Bounded Context 名稱與 story-to-context mapping，其餘 DDD 重型機具延後到 Evolution Triggers 觸發時再補。

---

## Phase B — Bounded Contexts（L0 必要產出）

### Bounded Context 1：PDF 抽取（PDF Extraction）

**對應 User Stories**：Story 1（抽 Abstract / Conclusion）、Story 2（抽 Figures / Caption）

**對應 Onion Modules**：
- `domain/paper_section.py`
- `domain/figure_item.py`
- `usecase/extract_paper.py`
- `usecase/abstract_reader.py`
- `adapter/pypdfium_reader.py`
- `infra/pypdfium_impl.py`

**Knowledge 錨點**：
- [[B_pdf_extractor]]（系統頂層）
- [[P_section_detect]]
- [[P_figure_extract]]
- [[P_pdf_layout]]（雙欄排版風險）

**邊界理由 (繁中)**：
> Story 1 與 Story 2 共用 pypdfium2 / pdfplumber 之 raw page parsing capability，且兩者都將 PDF 原始 bytes 翻譯成純資料 Domain object（PaperSection、FigureItem）。它們共享同一組外部相依（PDF library）、同一個失敗模式（雙欄排版偵測），因此屬同一個一致性邊界。與下個 context 切開的關鍵：本 context 不負責輸出格式（markdown），只負責「從 PDF 取結構」。

---

### Bounded Context 2：筆記組裝與批次（Note Assembly & Batch）

**對應 User Stories**：Story 3（組裝 Markdown）、Story 4（批次處理資料夾）

**對應 Onion Modules**：
- `domain/reading_note.py`
- `usecase/assemble_note.py`
- `usecase/batch_process.py`
- `adapter/markdown_writer.py`

**Knowledge 錨點**：
- [[P_md_format]]（Markdown reading note 格式）
- [[B_pdf_extractor]]（系統頂層；批次層級之 use case 入口）

**邊界理由 (繁中)**：
> Story 3 將 PaperSection + FigureItem 序列化為符合 [[P_md_format]] 4-block layout 的 markdown；Story 4 為批次協調器，遍歷資料夾呼叫 extract → assemble pipeline，並維護 error log。兩者共享同一個輸出介面（檔案系統 + markdown 規格）、同一個錯誤模式（單篇失敗不應中斷批次）。與 context 1 切開的關鍵：本 context 對 PDF 內部結構不可知，僅消費 context 1 之 Domain object。

---

## Phase C — Aggregates and Repositories（L0 跳過）

> 目前推薦級別為 L0，本步驟暫不產出 Aggregate Root。當專案成長至 L1 規模時（見 § Evolution Triggers），再行補上 PaperSection / ReadingNote 等候選 Aggregate Root 之 invariants 與 Repository ABC。
>
> L0 階段直接以 Step 2 之 Onion `domain/*.py` 模組作為實質的領域物件即可，毋須額外定義 Aggregate boundary 或 transactional scope。

---

## Phase D — Ubiquitous Language Glossary（L0 跳過）

> 目前推薦級別為 L0，本步驟暫不產出術語表。直接以 Step 2 之 Onion module 命名（`PaperSection`、`FigureItem`、`ReadingNote`、`PdfReader`）作為實質詞彙；若日後出現命名分歧（T1.1 觸發），再升級至 L1 並補產 5–15 條 glossary。

---

## Phase E — Domain Events + Context Map（L0 跳過）

> 目前推薦級別為 L0；本專案僅 2 個 context 且為同步線性呼叫（context 1 → context 2），無 async 反應需求；不產出 Domain Events、Context Map、Anti-Corruption Layer。
>
> Context 1 → Context 2 之資料流為直接函式呼叫（PaperSection / FigureItem 作為純資料 DTO 傳遞），毋須事件匯流排或 ACL 翻譯。

---

## Phase F — Evolution Triggers — 何時該升級

### 當前級別：L0

### 升級到 L1 的訊號

| Trigger | 條件 | 來源 |
|---|---|---|
| T1.1 詞彙分歧 | 若 PaperSection 在某 story 改叫 Section 或 TextBlock，且兩者並存超過 1 sprint | Evans 2003, Ch. 2「Ubiquitous Language」 |
| T1.2 跨 context 異動 | 若 ReadingNote 完成後又需回頭修改 PaperSection（如 reviewer 修正回灌） | Vernon 2013, Ch. 10「Aggregates」 |
| T1.3 測試脆弱 | 當單元測試需 mock 3+ 外部協作者才能驗證一條 business rule（如雙欄排版偵測規則） | Vernon 2013, Ch. 10 |
| T1.4 團隊規模跨過 3 人 | 同時 ≥ 3 人在此 codebase 工作 | Conway 1968 |
| T1.5 壽命跨過 6 個月 | 專案壽命延長至 ≥ 6 個月或被論文 / 產品依賴其可重現性 | Ford 2017,《Building Evolutionary Architectures》|

### 升級到 L2 的訊號（僅 L1 穩定後才考慮）

| Trigger | 條件 | 來源 |
|---|---|---|
| T2.1 Async 跨 context 通訊 | 出現「批次完成後通知外部系統」之非同步需求 | Vernon 2013, Ch. 8「Domain Events」 |
| T2.2 Legacy / 外部詞彙衝突 | 整合 Obsidian / Zotero 等外部系統且詞彙不一致 | Evans 2003, Ch. 14「Anti-Corruption Layer」|
| T2.3 Strangler Fig | 漸進式替換現有筆記系統 | Fowler 2004,「StranglerFigApplication」|
| T2.4 多團隊獨立發布 | 抽取 vs. 組裝由不同團隊維護並獨立發布 | Vernon 2013, Ch. 3「Context Maps」|
| T2.5 微服務邊界 | context 拆為獨立服務（unlikely for CLI 工具）| Newman 2015,《Building Microservices》|

**操作建議**：先以 L0 出貨；上線後 1–3 個月觀察上述訊號是否觸發，再重跑 Step 3 並輸出新版 `step3_ddd_model.md`（timestamped）。

---

## Phase G — Seed Correction

### Step 0 原始 DDD Seed

> 1 個 Bounded Context: PDF Extraction (derived from [[B_pdf_extractor]])

### Step 3 修正

- **Refined**：Step 0 預測 1 個 Bounded Context；Step 3 實際劃為 2 個（PDF 抽取 / 筆記組裝與批次）。理由：將「PDF 結構抽取」與「markdown 序列化 + 批次協調」拆開可避免下游 markdown 規格變動回灌污染 domain object，同時對齊 Onion 層中 domain ↔ adapter 的天然斷面。此非 Overturned，因 Step 0 Seed 並未否認可進一步切分，僅給了最粗粒度的猜測。

- **Confirmed**：核心領域確實圍繞 [[B_pdf_extractor]]，仍是單一 product domain；級別 L0 與 Seed 隱含的輕量基調一致。

> 不需 🔄 SEED CORRECTION 標記（非 overturned；僅 refined）。詳細 diff 見 `_seed_corrections.md`。

---

## 附錄 — Step 3 self-scan 結果

- 所有 Bounded Context 均具備 `[[CARD_ID]]` Knowledge 錨點（B_pdf_extractor / P_section_detect / P_figure_extract / P_md_format / P_pdf_layout）→ 無 L1-missing 違規。
- Aggregate / Glossary / Events 三段已明確標示為「L0 跳過」，無未錨定論述。
- 結論：本步驟無新增 `_unsupported_claims.md` 條目。
