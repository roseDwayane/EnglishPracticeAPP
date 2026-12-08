# Step 4 — SDLC 5 階段 × Deliverables × DoD（PDF Reading Notes Extractor）

> **專案規模**：L0（單人 / 3 個月 / 4 個 user story / 1 個子領域 / 0 個外部系統整合）
> **DoD 基調**：本專案為 L0 個人工具型專案，**所有重型流程（ARB 形式審查、SAST 商用掃描、SLA monitoring、PagerDuty 值班、零停機部署演練）皆省略**。改以「PI 自行 sign-off」「單人 self-review」「人工 smoke test」等輕量替代物達成等價的「我知道它可以放行了」效果。L0 → L1 升級訊號見 `step3_ddd_model.md` § Phase F。

---

## 一、5 階段主矩陣（Stage × Deliverables × DoD）

| 階段 | 本專案 Deliverables | DoD 量化指標（L0 已校準） | 主要 owner |
|------|--------------------|--------------------------|-----------|
| **需求工程 (Requirements Engineering)** | • Story 1-4 + INVEST 分數 + Scenarios（[[step1_user_stories.md]]）<br>• 三維需求拆解（[[step0_three_dim_decomposition.md]]）<br>• Knowledge 錨點清單（[[step0_knowledge_anchors.md]]） | • INVEST 達標率 ≥ 90%（S/E ≥ 3 的 story 數 / 總 story 數）→ 實測 4/4 = 100% 已達標<br>• 每個 story 至少 1 條 Given-When-Then scenario（4/4 已具備）<br>• PRD 省略；改以「PI 自行 sign-off `step1_user_stories.md`」記錄為達標<br>• Traceability：每個 story 至少對應 1 張 P 卡（[[P_section_detect]] / [[P_figure_extract]] / [[P_md_format]] / [[P_pdf_layout]]） | PI（單人即 PM＋研究者） |
| **系統設計 (System Design)** | • Onion 4-layer 對應表（[[step2_architecture_layers.md]]）<br>• Framework Survey + 主框架選擇 pypdfium2 + pdfplumber（[[step2_framework_survey.md]]）<br>• 依賴規則檢查 + Unplug Test（[[step2_dependency_check.md]]）<br>• 2 個 Bounded Contexts（[[step3_ddd_model.md]]）<br>• Aggregate / Glossary / Domain Events：L0 跳過 | • **ARB 形式審查省略**（單人專案無 reviewer pool）；改以「PI 自行 sign-off `step2_*.md` + `step3_ddd_model.md`」記錄為達標<br>• 依賴規則 0 紅燈違規（[[step2_dependency_check.md]] 已確認 0/0）<br>• Unplug Test Q1/Q2/Q4 全綠（[[step2_framework_survey.md]] § Unplug Test 已確認）<br>• Bounded Context 對 user story 1:1 mapping：BC1 ↔ Story 1-2、BC2 ↔ Story 3-4（[[step3_ddd_model.md]] § Phase B 已確認）<br>• API 合約：L0 不對外（CLI 工具），省略 OpenAPI；以 `usecase/extract_paper.py` 的 docstring + type hint 充當合約 | PI（單人即 Architect） |
| **開發實作 (Implementation)** | • Domain layer modules：`domain/paper_section.py`、`domain/figure_item.py`、`domain/reading_note.py`<br>• Application layer：`usecase/extract_paper.py`、`usecase/abstract_reader.py`、`usecase/assemble_note.py`、`usecase/batch_process.py`<br>• Adapter layer：`adapter/pypdfium_reader.py`、`adapter/markdown_writer.py`<br>• Framework / Driver：`infra/pypdfium_impl.py` | • **Code Review 形式省略**（無 non-author reviewer）；改以「commit 前 PI 自我 review checklist：依賴方向 / 命名 / docstring」3 點過關記錄為達標<br>• Linting：本機 `ruff check` 0 error（細節留 Step 5）<br>• **SAST 省略**（純本機 CLI、無網路 IO、無使用者輸入注入面）<br>• 模組命名一致 Step 2 Onion 表格命名（`PaperSection` / `FigureItem` / `ReadingNote` / `PdfReader`） | PI（單人 dev） |
| **系統測試 (Testing)** | • Domain layer unit tests（`tests/test_domain_*.py`）<br>• Adapter layer integration tests（5 篇 ground-truth PDF）<br>• BDD-style acceptance tests：直接把 Story 1-4 Scenario 翻成 pytest 函式即可，毋須 behave/pytest-bdd 框架<br>• 效能/負載測試：L0 省略 | • Domain 層 unit test 覆蓋率 ≥ 80%（細節留 Step 5）<br>• 4 個 Story Scenarios 對應之 acceptance test 全綠（4/4 pass）<br>• Story 1 雙欄 PDF Abstract / Conclusion 抽取準確率 ≥ 90%（5 篇 ground-truth PDF；來源：[[step1_user_stories.md]] Story 1 Scenario 1）<br>• Story 2 figure 對 caption 1:1 對應全綠（來源：[[step1_user_stories.md]] Story 2 Scenario 1）<br>• Story 4 異常 PDF 不中斷批次（來源：[[step1_user_stories.md]] Story 4 Scenario 1）<br>• **效能 P99 latency 省略**（單人本機批次無 latency 預算）<br>• 0 P0 bug at release time | PI（單人即 QA） |
| **部署維運 (Deployment & Operations)** | • Python wheel / 可執行 CLI entry point<br>• 1 頁 README + `usage.md` runbook<br>• 異常處理：error log 寫檔（per Story 4 Scenario）<br>• Monitoring / alerting：L0 省略 | • **零停機部署演練省略**（CLI 工具、無 server uptime 概念）<br>• **SLA uptime 不適用**（本機批次工具，非長駐服務）<br>• **MTTR 不適用**（同上；改以「重跑批次 < 5 分鐘」作為 user-perceived recovery）<br>• 部署 = `pip install -e .` 在 PI 本機 + Obsidian vault 可成功跑完 1 篇 PDF → markdown 端到端驗證<br>• Rollback：以 `git checkout <last-good-tag>` 替代（無正式 rollback 演練）<br>• **PagerDuty / 值班輪替省略**（PI 自己用就自己修） | PI（單人即 DevOps） |

---

## 二、Per-Deliverable 細節表

| Deliverable | 負責角色 | 預估時程 | 上游依賴 | 對應 Knowledge 卡 |
|-------------|---------|---------|---------|------------------|
| Story 1-4 + Scenarios + INVEST | PI | 已完成（Step 1） | Step 0 hypothesis | [[B_pdf_extractor]] |
| Onion 4 層對應 | PI | 已完成（Step 2） | Step 1 stories | [[B_pdf_extractor]] |
| Framework Survey（pypdfium2 + pdfplumber） | PI | 已完成（Step 2） | Step 1 stories | [[P_pdf_layout]] |
| 2 Bounded Contexts | PI | 已完成（Step 3） | Step 2 layers + Step 1 stories | [[B_pdf_extractor]], [[P_md_format]] |
| `domain/paper_section.py` | PI | sprint 1 | Step 2 layer table | [[P_section_detect]] |
| `domain/figure_item.py` | PI | sprint 1 | Step 2 layer table | [[P_figure_extract]] |
| `domain/reading_note.py` | PI | sprint 2 | Step 2 layer table | [[P_md_format]] |
| `usecase/extract_paper.py` + `usecase/abstract_reader.py` | PI | sprint 2 | Domain modules | [[P_section_detect]], [[P_figure_extract]] |
| `usecase/assemble_note.py` | PI | sprint 3 | `domain/reading_note.py` | [[P_md_format]] |
| `usecase/batch_process.py` | PI | sprint 4 | 上述全部 usecase | [[B_pdf_extractor]] |
| `adapter/pypdfium_reader.py` + `infra/pypdfium_impl.py` | PI | sprint 1-2 | `usecase/abstract_reader.py` 介面 | [[P_pdf_layout]] |
| `adapter/markdown_writer.py` | PI | sprint 3 | `domain/reading_note.py` | [[P_md_format]] |
| Domain unit test suite | PI | 與對應模組同 sprint | Domain modules | — |
| 5 篇 ground-truth PDF + acceptance test | PI | sprint 4-5 | 4 個 Story Scenarios | [[P_pdf_layout]] |
| README + usage.md | PI | sprint 5（收尾） | 全部 deliverable | — |

> **預估時程說明**：以「sprint」為粗略單位（2 週/sprint，3 個月 ≈ 6 sprint）。詳細 sprint 分配與 story 排序留 Step 6 `implement-agile`。

---

## 三、健康度指標基線（L0 校準後）

| 指標 | 合格閾值 | 紅燈閾值 | 對應 SDLC 階段 | L0 備註 |
|------|---------|---------|---------------|--------|
| Domain 層單元測試覆蓋率 | ≥ 80% | < 60% | 系統測試 | 來源：`implement.md` § 系統測試基線 |
| Domain 層單元測試執行時間 | < 5 秒（full suite） | > 30 秒 | 系統測試 | 來源：`implement.md` § SDLC 基線；L0 4 story 應遠低於此 |
| Domain 層單元測試 Mock 數量 | 0（零 mock；Domain 為純函式/資料類別） | ≥ 3 | 系統測試 | 來源：`implement.md` § SDLC 基線；同時為 T1.3 升級訊號之觀測點 |
| Story 1 Abstract / Conclusion 抽取準確率（5 篇 ground-truth） | ≥ 90% | < 75% | 系統測試 | 來源：[[step1_user_stories.md]] Story 1 Scenario 1 |
| 本機端到端 PDF → markdown 跑通時間（單篇） | < 10 秒 | > 60 秒 | 部署維運 | 來源：使用者預期（手動 5 分鐘 → 工具應 < 1 分鐘），給 10 秒 budget |

> **省略項目（明示）**：CI pipeline 端到端時間（無 CI；本機跑）、MTTR（不適用）、SLA uptime（不適用）、SAST critical 漏洞數（省略）、PR review turnaround（無 PR 流程）。
> Step 5 `implement-devops` 將就此 5 條 L0 baseline 補上 per-layer test pyramid 與 hooks-level（pre-commit）細節，但不會再加上不適用的維運指標。

---

## 四、L0 → L1 重型流程觸發條件（與 Step 3 一致）

當下列任一訊號觸發時，本份 `step4_sdlc_dod.md` 應重跑並升級至 L1 規格（ARB 形式化、Code Review 強制 reviewer、SLA 與 MTTR 重新計入、CI pipeline 上線）：

| 觸發條件 | 來源 |
|---------|-----|
| 團隊規模 ≥ 2 人（出現 non-author reviewer） | [[step3_ddd_model.md]] § Phase F T1.4 |
| 專案壽命延長至 ≥ 6 個月 / 被論文或外部使用者依賴 | [[step3_ddd_model.md]] § Phase F T1.5 |
| Domain unit test 需 mock ≥ 3 個外部協作者 | [[step3_ddd_model.md]] § Phase F T1.3（同時撞紅 § 三的 Mock 數量紅燈） |
| 工具被部署成 Web service 或長駐 daemon | 新訊號（撞 SLA / MTTR 適用性） |

---

## 附錄 — Step 4 self-scan 結果

- 所有量化 DoD 閾值來源已標示：
  - INVEST ≥ 90% / Domain coverage ≥ 80% / unit test < 5s / mock = 0 → `implement.md` § SDLC 基線
  - Abstract / Conclusion 準確率 ≥ 90% → [[step1_user_stories.md]] Story 1 Scenario 1
  - figure ↔ caption 1:1、批次不中斷 → [[step1_user_stories.md]] Story 2 / 4 Scenario 1
  - 端到端 < 10 秒 → 使用者預期推導（在 § 三表格內已標示來源「使用者預期」）
- 所有「省略」項目都明確說明理由（單人專案 / CLI 工具 / 本機批次）而非未錨定論述
- 結論：本步驟無新增 `_unsupported_claims.md` 條目
