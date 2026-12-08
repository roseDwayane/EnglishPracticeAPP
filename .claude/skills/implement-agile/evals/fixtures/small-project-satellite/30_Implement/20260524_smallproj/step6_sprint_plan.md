# Step 6 — Sprint Plan + Story Sequencing + Iteration Cadence（PDF Reading Notes Extractor）

> **專案規模**：L0（單人 / 3 個月 / 4 個 user story / 2 個 Bounded Context / 0 個外部系統整合）
> **Sprint 數**：4 sprints × 2 週 = 8 週實作（剩 ~4 週為前置 + 收尾 buffer，對齊 Step 0 之 3 個月時程）
> **Ceremony 基調**：L0 輕量 — Sprint Review 15 分鐘 / Retro 15 分鐘 / Planning 30 分鐘；無 planning poker、無 PR review turnaround SLA（無 PR 流程）
> **單人專案備註**：本 sprint plan 之「團隊」即 PI 一人；本文中保留 Sprint Review / Retro 用語以延續 Agile 規格，但實際執行為 PI 自我 demo 與自我回顧

---

## Phase A — Story Sequencing

### A1. 排程單位清單（schedulable units）

| 單位 ID | 名稱 | INVEST (I/N/V/E/S/T) | Onion 模組 | Knowledge 卡 | Bounded Context |
|--------|------|---------------------|-----------|-------------|----------------|
| Story 1 | 抽取 Abstract / Conclusion | 4/4/5/4/4/5 | `domain/paper_section.py`, `usecase/abstract_reader.py`, `adapter/pypdfium_reader.py` | [[P_section_detect]], [[P_pdf_layout]] | BC1 PDF 抽取 |
| Story 2 | 抽取 Figures / Caption | 4/4/4/3/4/4 | `domain/figure_item.py`, `usecase/extract_paper.py`, `infra/pypdfium_impl.py` | [[P_figure_extract]], [[P_pdf_layout]] | BC1 PDF 抽取 |
| Story 3 | 組裝 Markdown Reading Note | 3/5/5/4/5/5 | `domain/reading_note.py`, `usecase/assemble_note.py`, `adapter/markdown_writer.py` | [[P_md_format]] | BC2 筆記組裝與批次 |
| Story 4 | 批次處理整個資料夾 | 4/5/4/5/5/4 | `usecase/batch_process.py` | [[B_pdf_extractor]] | BC2 筆記組裝與批次 |

> **觀察**：總計 4 個 story，零 escalated UC（`step0_implement_session.json` § `step1_escalated_use_cases: 0`）。INVEST S 分數皆 ≥ 4，無需 UC 拆分，可直接排程（依 `references/sprint_estimation_templates.md` § INVEST → Sprint mapping，S=4 → 1 sprint、S=5 → < 1 sprint 可與其他 small story 合併）。

---

### A2. 依賴偵測

| Story | 上游依賴 | 依賴強度 | 偵測依據 |
|------|---------|---------|---------|
| Story 1 | 無 | — | INVEST I=4；不依賴其他 story；可獨立啟動 |
| Story 2 | 無 | — | INVEST I=4；與 Story 1 共用 PDF library 但不共用程式邏輯，可平行 |
| Story 3 | Story 1, Story 2 | **硬依賴**（hard） | INVEST I=3 已明示「需 Story 1, 2」；驗收 Scenario 1 之 Given 條件即為「Story 1, 2 之抽取結果」；`step4_sdlc_dod.md` § 二亦標示 Story 3 排於 sprint 3（在 Story 1, 2 之 sprint 1-2 之後） |
| Story 4 | Story 3 | **硬依賴**（hard） | Story 4 為批次協調器，遍歷資料夾呼叫「extract → assemble」pipeline，需 Story 3 之 markdown 組裝完成；`step3_ddd_model.md` § BC2 邊界理由明示 batch_process 為 assemble_note 之上游消費者 |

**軟依賴**（可 mock 起跑）：無。本專案線性管線且單人開發，無需以 mock 起跑下游 story。

---

### A3. 關鍵路徑（Critical Path）

```text
Story 1  ─┐
          ├──▶ Story 3 ──▶ Story 4
Story 2  ─┘
```

**關鍵路徑**：**Story 1（或 2）→ Story 3 → Story 4**，共 3 環。

- 路徑長度：3 個 story
- Story 1 與 Story 2 無互相依賴可平行；但因單人開發，實際仍需序列完成
- 整體最短理論時程 = 3 sprints（若 Story 1 + Story 2 能在同一 sprint 完成）
- 本 sprint plan 將以 4 sprints 排程，預留 1 sprint 作為驗收 + 收尾，對齊 Step 4 § 二之「sprint 4-5 為 acceptance test + README」規劃

> **延遲傳播提醒**：任何前序 story 延遲將整條路徑後推；尤其 Story 1（Abstract / Conclusion 偵測準確率 ≥ 90%）為品質門檻最高之 story，若 sprint 1 未達 90% 準確率 → Story 3, 4 應延入下個 sprint，不要強行平行展開。

---

## Phase B — Sprint Plan

### Sprint 1: PDF 抽取核心（Weeks 1-2）

**Sprint Goal**：完成 Abstract / Conclusion 段落抽取，並對 5 篇 ground-truth PDF 達 ≥ 90% 準確率
**Stories in scope**：Story 1
**對應 SDLC 階段**（per Step 4）：需求工程（已完成）+ 系統設計（已完成）+ 開發實作（早期）+ 系統測試（domain unit test）
**對應 Bounded Context**（per Step 3）：BC1 PDF 抽取
**Deliverables**：
- `domain/paper_section.py`（PaperSection 純資料物件）
- `usecase/abstract_reader.py`（Abstract / Conclusion 偵測 use case）
- `adapter/pypdfium_reader.py`（PDF library adapter）
- `infra/pypdfium_impl.py`（pypdfium2 + pdfplumber 實作）
- `tests/test_domain_paper_section.py`（domain unit test，≥ 80% 覆蓋率，0 mock）
- 5 篇 ground-truth PDF 採集 + Abstract / Conclusion 人工標註（驗收基底）

**Sprint Review Demo**：對 1 篇雙欄 IEEE PDF 跑 `python -m usecase.abstract_reader sample.pdf`，輸出 abstract_text 與 conclusion_text；對 5 篇 ground-truth 子集執行 acceptance test 並展示 ≥ 90% 準確率

**INVEST 依據**：Story 1 之 S=4 → 對應 1 sprint（per `references/sprint_estimation_templates.md` § INVEST → Sprint mapping）；E=4 表示估算明確，無需提前拆分

---

### Sprint 2: Figure 抽取（Weeks 3-4）

**Sprint Goal**：完成 figure 抽取與 figure ↔ caption 1:1 對應
**Stories in scope**：Story 2
**對應 SDLC 階段**：開發實作（中期）+ 系統測試
**對應 Bounded Context**：BC1 PDF 抽取（與 Sprint 1 同 context，無 onboarding 切換成本）
**Deliverables**：
- `domain/figure_item.py`（FigureItem 純資料物件）
- `usecase/extract_paper.py`（整合 Story 1 之 abstract_reader + 本 sprint 之 figure 抽取）
- `tests/test_domain_figure_item.py`（domain unit test）
- 5 篇 ground-truth PDF 之 figure ground-truth（人工標註 caption 對應）
- figure 偵測 + caption pairing 演算法

**Sprint Review Demo**：對含 5 張 figure 之 PDF 跑 figure 抽取，展示 5 個 PNG + 5 行 caption 之 1:1 對應；展示 acceptance test 全綠

**INVEST 依據**：Story 2 之 S=4 → 1 sprint；E=3（figure 偵測 tricky）為本 sprint 主要風險，已預留整個 sprint 不混合其他 story

**風險與緩解**：
- figure 偵測準確率 < 90% → 觸發紅燈時延入 Sprint 3 修補（會壓縮 Sprint 3 之 Story 3 工時，必要時 Story 4 延至 Sprint 5）
- pypdfium2 對 vector figure 解析不足 → fallback 至 pdfplumber（Step 2 framework survey 已預備）

---

### Sprint 3: Markdown 組裝（Weeks 5-6）

**Sprint Goal**：將 Sprint 1 + 2 之 PaperSection / FigureItem 序列化為符合 [[P_md_format]] 之 4 區塊 markdown，並以 Obsidian 渲染驗證
**Stories in scope**：Story 3
**對應 SDLC 階段**：開發實作（中期）+ 系統測試
**對應 Bounded Context**：BC2 筆記組裝與批次（**跨 context 切換**）
**Deliverables**：
- `domain/reading_note.py`（ReadingNote 純資料物件，含 4 區塊結構：frontmatter / summary callout / conclusion callout / figures section）
- `usecase/assemble_note.py`（組裝 use case）
- `adapter/markdown_writer.py`（檔案系統 IO adapter）
- `tests/test_domain_reading_note.py`（domain unit test）
- 5 篇 ground-truth PDF 對應之 markdown golden output（人工標註）

**Sprint Review Demo**：對 Sprint 1 + 2 之輸出跑 `assemble_note`，展示產出符合 [[P_md_format]] 4 區塊 layout 之 .md 檔；以 Obsidian 開啟驗證 callout 與 figure embedding 渲染正確

**INVEST 依據**：Story 3 之 S=5 → < 1 sprint 但因為跨 context 切換 + 涉及 [[P_md_format]] 規格細節（frontmatter / tags / callout 語法），保守給 1 sprint，預留時間做 markdown round-trip 驗證

**跨 context 切換成本**：BC1 → BC2 涉及領域物件介面定義（PaperSection / FigureItem 如何被 ReadingNote 消費）。建議 sprint 開始第 1 日先做 30 分鐘介面 sketch（PaperSection / FigureItem 之 attribute 與 ReadingNote 之 input contract），避免 sprint 中段才發現上游欄位不足。

---

### Sprint 4: 批次處理 + 收尾（Weeks 7-8）

**Sprint Goal**：完成批次 CLI、acceptance test 全綠、釋出 v0.1 並於 Obsidian vault 端到端跑通
**Stories in scope**：Story 4
**對應 SDLC 階段**：開發實作（後期）+ 系統測試 + 部署維運
**對應 Bounded Context**：BC2 筆記組裝與批次
**Deliverables**：
- `usecase/batch_process.py`（批次協調器 + error log）
- CLI entry point（`pyproject.toml` scripts entry，per Step 4 § 一部署維運）
- 4 個 Story Scenarios acceptance test 全綠（per Step 4 DoD）
- README + `usage.md` runbook
- 端到端驗證：對 1 個含 ≥ 5 篇 PDF 之資料夾跑批次，異常 PDF 不中斷，產出對應 .md 至輸出資料夾
- `pip install -e .` 部署驗證

**Sprint Review Demo**：對含 5 篇 PDF（含 1 篇刻意損毀）之資料夾跑 `pdf-extractor batch input/ output/`，展示產出 4 份 .md + 1 條 error log，整批不中斷；展示 README 步驟可由零開始重現

**INVEST 依據**：Story 4 之 S=5 → < 1 sprint；但因合併收尾任務（acceptance test full pass、README、部署驗證），給滿 1 sprint

**端到端驗證**（per Step 4 § 三健康度指標）：
- 單篇 PDF → markdown < 10 秒
- Domain 層 unit test < 5 秒 full suite
- Domain 層 0 mock

---

### B3. Sprint 總覽表

| Sprint # | Weeks | Sprint Goal | Stories | Bounded Context | 主要驗收指標 |
|----------|-------|-------------|---------|----------------|-------------|
| 1 | 1-2 | PDF Abstract / Conclusion 抽取 | Story 1 | BC1 PDF 抽取 | 5 篇 ground-truth 準確率 ≥ 90% |
| 2 | 3-4 | Figure 抽取 + caption pairing | Story 2 | BC1 PDF 抽取 | figure ↔ caption 1:1 全綠 |
| 3 | 5-6 | Markdown 組裝（4 區塊 layout） | Story 3 | BC2 筆記組裝與批次 | Obsidian 渲染驗證通過 |
| 4 | 7-8 | 批次處理 + 收尾釋出 | Story 4 | BC2 筆記組裝與批次 | 端到端 < 10 秒 / 異常不中斷 / 4 Scenarios 全綠 |

**總計**：4 sprints × 2 週 = 8 週；對齊 Step 0 § 三「3 個月」之時程（剩 ~4 週 buffer 涵蓋 ground-truth PDF 標註、Step 0-5 規劃時間、上線後緩衝）。

---

## Phase C — Iteration Cadence

### 每 Sprint 結束收集之指標（L0 校準）

| 指標 | 來源 | L0 合格閾值 | 用途 / 紅燈動作 |
|------|------|------------|----------------|
| BDD scenarios 通過率 | Step 4 § Testing DoD | ≥ 90% | 未達 → 該 sprint 故事延入下個 sprint，重排路徑 |
| Domain layer 覆蓋率 | Step 4 § Testing DoD | ≥ 80%（L0 校準後門檻） | 未達 → 補測試後才能 close sprint |
| Domain layer 單元測試執行時間 | Step 4 § 三健康度指標 | < 5 秒 full suite | 未達 → 檢查是否有 IO 滲入 domain layer（Onion 違規） |
| Domain layer mock 數量 | Step 4 § 三健康度指標 | 0 | 出現 ≥ 1 mock → 撞 T1.3 升級訊號，需檢視 BC 劃分 |
| Story 1 抽取準確率 | Story 1 Scenario 1 | ≥ 90%（5 篇 ground-truth） | < 90% → 延入下 sprint 修補 |
| 單篇端到端跑通時間 | Step 4 § 三健康度指標 | < 10 秒 | > 10 秒 → 檢查 PDF library 使用方式（不擋 sprint close，列入後續優化） |
| Velocity（每 sprint 完成 story 數） | 自我記錄 | TBD；Sprint 1 結束才有 baseline | Sprint 2+ 連 2 次偏差 > 20% → 重新校準估算（per `references/sprint_estimation_templates.md` § Velocity calibration） |

> **L1 才適用、本專案不採之指標**（明示）：Code Review turnaround（無 PR 流程）、PR review SLA（無 reviewer pool）、CI pipeline 端到端時間（無 CI；本機跑）、MTTR / SLA uptime（CLI 工具不適用，per Step 4 § 一）。

### Sprint 結束後動作（L0 lightweight ceremonies）

L0 單人專案之 ceremony 採輕量化版本，總計每 sprint 額外時間 < 1 小時：

1. **Sprint Review**（15 分鐘）：
   - PI 對自己跑一次 demo（或對 supervisor 跑）
   - 把 demo 過程截圖或錄影存入 session folder
   - 任何 stakeholder feedback 直接寫入下個 sprint 之 backlog

2. **Sprint Retrospective**（15 分鐘）：
   - 寫下 3 件「順利 / 不順利」之事項到 `retro_sprint_N.md`
   - 1 個下 sprint 要改的 process（例：「Sprint 1 之 ground-truth 標註花了 2 天 → Sprint 2 改先標一半開工」）

3. **Sprint Planning**（30 分鐘）— for next sprint：
   - 確認下 sprint 之 story（per Phase B allocation 起點）
   - 若上 sprint 有延遲 → 調整本 sprint scope
   - 若 velocity 偏差 > 20% → 重估剩餘 sprint 計畫

> **省略項目**：planning poker（單人無多人估算需求）、daily standup（單人無同步需求；改以 commit message + 每日結束時自我 5 分鐘 wrap-up）、Sprint Goal stakeholder 簽核形式化（改以 PI 自行 sign-off）。

### Feedback channels（L0 校準）

- **Stakeholder feedback**：PI 自身即主要 stakeholder；若有 supervisor / 共同研究者，每 2 週 sprint review 同步一次
- **Bug reports**：GitHub Issues（單人 repo 仍建議用 issue 追 bug，避免遺漏）；本機開發階段亦可直接寫入 `_bugs.md`
- **Knowledge gaps discovered mid-sprint**：append 至 `_unsupported_claims.md`，由 PI 在 sprint 結束時審查
- **5 篇 ground-truth PDF 之 user feedback**：每完成 1 個 story 即跑 5 篇 ground-truth 驗證，異常案例直接觸發後續 sprint backlog

---

## Phase D — Seed Correction

### Step 0 原始 Agile Seed

> 6 sprint 完成

### Step 6 修正

- **Confirmed**：採 Agile sprint-based 規劃；採 2 週 sprint 為單位；總體 3 個月時程上限不變。

- **Refined**：Step 0 預估「6 sprints 完成」實際上 high-balled 了實作 sprint 數量。Step 6 細排後得 **4 個實作 sprints**（8 週），剩餘 ~4 週為前置（hypothesis、Knowledge 錨點、step1-5 規劃、5 篇 ground-truth PDF 採集標註）+ 上線後 buffer（README 補完、Obsidian vault 端整合測試）。若把前置 + 收尾也計成 sprint，總體仍接近 6 sprints；但「實作 sprint」應修正為 **4**。

  詳細差異：

  | 項目 | Step 0 Seed | Step 6 校準 |
  |------|------------|------------|
  | 實作 sprint 數 | 6 | **4** |
  | Sprint 長度 | 未指定（隱含 2 週） | 2 週（確認） |
  | 總工期 | 12 週（6 sprints × 2 週） | 8 週實作 + 4 週前置 / 收尾 = 12 週（總工期一致） |
  | Critical path 長度 | 未指定 | 3 環（Story 1/2 → Story 3 → Story 4） |
  | Ceremony 強度 | 未指定 | L0 lightweight（< 1 小時 / sprint ceremony 總時數） |

- **Overturned**：無。Step 0 Seed 僅給粗略 sprint 數估計，未做嚴格承諾；Step 6 為 refinement 而非 overturn。

> 不需 🔄 SEED CORRECTION 標記（非 overturned；僅 refined）。詳細 diff 已 append 至 `_seed_corrections.md`。

↩️ Refined in step6_sprint_plan.md § Phase D

---

## 附錄 — Step 6 self-scan 結果

- **所有 sprint goal 皆為 demo-able 句式**：Sprint 1「對 5 篇 ground-truth PDF 達 ≥ 90% 準確率」、Sprint 2「figure ↔ caption 1:1 對應」、Sprint 3「4 區塊 markdown 並以 Obsidian 渲染驗證」、Sprint 4「批次端到端 < 10 秒 / 異常不中斷」皆對應可展示之具體成果。
- **所有 INVEST 依據皆引用 `step1_user_stories.md` 之實測分數**（Story 1 S=4 / Story 2 S=4 / Story 3 S=5 / Story 4 S=5），無臆測。
- **critical path 來源已標示**：依賴強度與序列均對應 `step1_user_stories.md` Story 3 之「需 Story 1, 2」與 `step3_ddd_model.md` § BC2 之邊界理由。
- **所有 L0 省略項目皆有明示理由**（單人無 PR、無 CI、CLI 不適用 MTTR / SLA、planning poker 單人不適用），非未錨定論述。
- **velocity baseline 未提前假設**：明示 Sprint 1 才會建立 baseline、Sprint 2+ 才用滾動平均（per `references/sprint_estimation_templates.md` § Velocity calibration），未出現「velocity = X 點」之臆測。
- **跨 context 切換已明示成本**：Sprint 2 → Sprint 3（BC1 → BC2）已預留 30 分鐘介面 sketch；其他 sprint 間 context 連續無切換。
- **結論**：本步驟無新增 `_unsupported_claims.md` 條目。
