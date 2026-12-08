# Step 5 — DevOps 策略（PDF Reading Notes Extractor）

> **專案規模**：L0（單人 / 3 個月 / 4 個 user story / 1 個子領域 / 0 個外部系統整合）
> **DDD 級別**：L0 — Sketch（2 個 Bounded Context，不含 Aggregate / Glossary / Domain Events）
> **主框架**：pypdfium2 + pdfplumber
> **DevOps 基調**：本步驟在 Step 4 DoD 矩陣之上補上 (a) 對應 Onion 4 層的 Test Pyramid、(b) CI/CD pipeline 對應、(c) 部署策略選擇、(d) 量化健康度指標、(e) Seed Correction 對齊 Step 0 DevOps Seed（「單元測試足夠；CI 為 pytest single-job」）。
> **L0 校準聲明**：所有「不適用」項目（blue-green / canary / MTTR / SLA / PagerDuty）皆明示省略並標註 Evolution Triggers，與 Step 3 § Phase F 一致。

---

## 一、Test Pyramid（對應 Onion 4 層）

### 1.1 金字塔比例（L0 校準）

| 層級 | Onion 對應 | 測試類型 | 數量比例（L0 預估） | 執行時間目標 |
|------|-----------|---------|---------------------|-------------|
| 底層（最多） | Entities / Domain | Pure unit tests（無 mock） | ≈ 60%（約 18–25 條） | < 1 秒 |
| 中層 | Use Cases / Application | Mocked unit tests（mock `PdfReader` Port） | ≈ 25%（約 8–10 條） | < 2 秒 |
| 上層 | Interface Adapters | Integration tests（真實 pypdfium2 + 樣本 PDF） | ≈ 10%（約 3–5 條） | < 10 秒 |
| 頂層（最少） | Frameworks & Drivers | Smoke / E2E（單篇 PDF → markdown 端到端） | ≈ 5%（約 2 條） | < 30 秒 |

> **總執行時間目標**：full suite < 60 秒（單人本機 dev loop 友善）
> **L0 比例調整理由**：因 Domain 層為 `frozen=True` dataclass，多為不變量驗證；Use Case 層為純函式 + 1 個 mock（`PdfReader`），不堆 mock 層數（呼應 § 三 Mock = 0 ~ 1 紅燈閾值）。

### 1.2 各層測試詳細規格

#### Layer 1 — Domain Pure Unit Tests

**範圍**：`domain/paper_section.py`、`domain/figure_item.py`、`domain/reading_note.py`、`domain/errors.py`

**測試重點（對應 Step 4 Phase A 不變量）**：
- `PaperSection.text` 非空、`page_start ≤ page_end`、`0.0 ≤ confidence ≤ 1.0`
- `FigureItem.index ≥ 1`、`image_path.suffix == ".png"`
- `ReadingNote.abstract.kind == "abstract"`、`figures` index 嚴格遞增
- `ReadingNote.tags` 不含空白或 `#`（Obsidian 規則）
- Error class 樹結構（`SectionNotFound` 為 `PdfExtractError` 子類）

**約束**：
- **0 mock**（純函式 / 純資料類別）
- 不碰檔案系統、不碰網路、不開 PDF
- 工具：pytest + `pytest.raises`

**對應 Knowledge 卡**：[[P_section_detect]]、[[P_figure_extract]]、[[P_md_format]]

---

#### Layer 2 — Application Mocked Unit Tests

**範圍**：`usecase/extract_paper.py`、`usecase/assemble_note.py`、`usecase/batch_process.py`

**測試重點**：
- `extract_paper`：注入 fake `PdfReader`（in-memory 回傳預設 `PaperSection`/`FigureItem`），驗證流程協調
- `assemble_note`：純函式 — 給定 abstract/conclusion/figures → 預期 `ReadingNote`，驗證 frontmatter tags 過濾、figure 排序
- `batch_process`：fake `PdfReader` + fake `MarkdownWriter`，驗證
  - Story 4 AC：1 篇 fail 不中斷其餘（`BatchResult.failed` 累積、`succeeded` 不空）
  - error log 寫入正確
  - 不 catch `BaseException`（用 `KeyboardInterrupt` 注入確認穿透）

**約束**：
- **每測試 mock 數量 ≤ 1**（僅 mock `PdfReader` Port；不 mock 真實 pypdfium）
- 若需 mock ≥ 3 個協作者 → 觸發 T1.3 升級訊號（DDD 升 L1）

**對應 Knowledge 卡**：[[B_pdf_extractor]]、[[P_md_format]]

---

#### Layer 3 — Adapter Integration Tests

**範圍**：`adapter/pypdfium_reader.py`、`adapter/markdown_writer.py`

**測試重點**：
- `PypdfiumReader.read_sections`：以 5 篇 ground-truth PDF（Step 4 § 二指定）跑 abstract / conclusion 抽取，準確率 ≥ 90%（Story 1 AC）
- `PypdfiumReader.read_figures`：含 5 figure 的 PDF → 5 PNG + 5 caption，1:1 對應（Story 2 AC）
- `MarkdownWriter.write`：給定 fixture `ReadingNote` → 比對 golden file（Step 4 Phase E 模板），確認 4 區塊齊全
- `[[P_pdf_layout]]` 雙欄 vs. 單欄 PDF 偵測（`two_column_threshold=0.55`）

**約束**：
- 使用真實 pypdfium2 + pdfplumber（**不 mock 外部 library**）
- 測試資料 = 5 篇 ground-truth PDF（提交到 `tests/fixtures/pdfs/`），含 ≥ 2 篇雙欄
- 工具：pytest + `tmp_path` fixture（PNG 落地用）

**對應 Knowledge 卡**：[[P_pdf_layout]]、[[P_figure_extract]]、[[P_md_format]]

---

#### Layer 4 — Framework / Driver Smoke Tests

**範圍**：CLI entry point + `infra/pypdfium_impl.py` + 真實檔案系統

**測試重點**：
- E2E smoke：`python -m pdf_extractor sample.pdf --out=/tmp/out` → 產生 `.md` + PNG，內容 spot-check
- Batch E2E：丟一個含 3 篇 PDF（其中 1 篇刻意壞檔）的資料夾，驗證
  - 2 篇成功 .md
  - 1 篇進 error log
  - 退出碼為 0（批次本身成功）

**約束**：
- 純黑盒 — 走真實 CLI subprocess（用 `subprocess.run`）
- 不嵌入 pytest assertion 細節到 production code
- 1 個 happy path + 1 個 batch with failure = 共 2 條

**對應 Knowledge 卡**：[[B_pdf_extractor]]

---

### 1.3 反金字塔風險檢查（L0 適用）

| 風險訊號 | L0 預設值 | 觀測點 |
|---------|----------|--------|
| 倒金字塔（E2E 多於 unit） | 預設不會：Domain 18+ vs E2E 2 | full suite < 60s 即綠 |
| 沙漏（缺中層） | 預設不會：Application mocked tests 8–10 條 | mock 平均數 ≤ 1 |
| 冰淇淋（手動測過頭） | L0 接受：5 篇 ground-truth PDF 半人工驗證 OK | Story 1 抽取準確率 ≥ 90% |

---

## 二、CI/CD Pipeline Map

### 2.1 觸發矩陣（哪一層改動觸發哪一條 pipeline）

| 變動位置 | 觸發 pipeline | 執行內容 | 預計耗時 |
|---------|--------------|---------|---------|
| `domain/*.py` | **fast-lane** | ruff + Domain unit tests | < 10 秒 |
| `usecase/*.py` | **fast-lane** | ruff + Domain + Application unit tests | < 15 秒 |
| `adapter/*.py` 或 `infra/*.py` | **full-lane** | 上述 + Adapter integration tests | < 30 秒 |
| CLI / `pyproject.toml` / `tests/fixtures/pdfs/` | **full-lane + smoke** | 上述 + E2E smoke | < 90 秒 |
| `docs/*.md` 純文件 | **docs-lane** | markdown lint only | < 5 秒 |

> **L0 注意**：實作上不必真的拆 3 條 GitHub Actions workflow；可以單一 `ci.yml` 用 `paths:` filter 跳過不必要步驟即可。

### 2.2 GitHub Actions 配置（單一 job，L0 簡化版）

```yaml
# .github/workflows/ci.yml
name: ci
on: [push, pull_request]
jobs:
  test:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4
      - uses: actions/setup-python@v5
        with: { python-version: "3.11" }
      - run: pip install -e ".[dev]"
      - run: ruff check .
      - run: pytest -x --cov=src --cov-fail-under=80
      - run: python -m pdf_extractor tests/fixtures/pdfs/sample.pdf --out=/tmp/smoke
```

**L0 設計決策**：
- 單 job、單 Python 版本（3.11）— 不矩陣化 OS × 多版本
- `--cov-fail-under=80` 對應 Step 4 Domain 80% 閾值
- E2E smoke 直接內嵌為 pipeline 末步驟，不獨立 job

### 2.3 Pre-commit Hooks（本機快速反饋）

```yaml
# .pre-commit-config.yaml
repos:
  - repo: https://github.com/astral-sh/ruff-pre-commit
    rev: v0.4.0
    hooks:
      - id: ruff
      - id: ruff-format
  - repo: local
    hooks:
      - id: pytest-domain-only
        name: pytest domain layer
        entry: pytest tests/test_domain_*.py -x -q
        language: system
        pass_filenames: false
```

> **理由**：pre-commit 只跑 Domain layer pure unit（< 1 秒），不跑 Adapter integration（避免每次 commit 等 10 秒）。

### 2.4 省略項目（L0 明示）

| 省略 | 理由 | 升級訊號 |
|------|------|---------|
| Matrix build（多 OS × 多 Python） | 單人本機 Mac 開發；CI 跑 Ubuntu 一份足夠 | T1.4 團隊 ≥ 3 人 / T1.5 壽命 ≥ 6 月 |
| Docker image build | CLI 工具，不容器化 | 若包成 long-running daemon |
| SAST（CodeQL / Bandit） | 純本機 CLI、無網路 IO、無 user input 注入面 | 若開外網 API |
| Container registry push | 同上 | 同上 |
| Dependency vulnerability scan（Dependabot 細粒度） | 接受 GitHub 預設 Dependabot 提示即可 | T1.5 壽命 ≥ 6 月 |
| Multi-stage staging environment | 本機 = 唯一環境 | 若被外部使用者依賴 |

---

## 三、部署策略選擇

### 3.1 候選比較

| 策略 | L0 是否適用 | 理由 |
|------|------------|------|
| Trunk-based | ✅ 採用 | 單人開發、單一 main 分支、無需長壽 feature branch |
| GitFlow | ❌ | 過度繁複（develop/release/hotfix 對 1 人沒意義） |
| Blue-Green | ❌ 不適用 | CLI 工具，無「server uptime」概念 |
| Canary | ❌ 不適用 | 無生產流量可分流 |
| Rolling | ❌ 不適用 | 無多實例集群 |

### 3.2 最終選擇：Trunk-Based + Tag-Based Release

**流程**：
1. 所有變動直接 commit 到 `main`（或短壽 feature branch < 1 day）
2. CI 綠燈 → 自動 `pip install -e .` 在 PI 本機 + 跑 1 篇 PDF 端到端驗證
3. 達到 milestone（如 sprint 末）→ 打 git tag `v0.1.0`、`v0.2.0`...
4. Rollback = `git checkout <last-good-tag>` + `pip install -e .` 重新安裝

**release cadence**（L0 預估）：
- Sprint 1–4：每 sprint 末打一個 dev tag（v0.1 / v0.2 / v0.3 / v0.4）
- Sprint 5–6：收尾出 `v1.0`（README + usage.md 完成）

### 3.3 Rollback 演練（L0 簡化）

| 場景 | 動作 | 預計耗時 |
|------|------|---------|
| 新 tag 跑壞 ground-truth | `git checkout v<last-good>` + `pip install -e .` | < 2 分鐘 |
| 跨 tag 跑壞 markdown 格式 | 同上 + 重跑 batch | < 5 分鐘 |
| Obsidian vault 內容被誤覆寫 | 從 vault git history 還原（外部依賴 Obsidian 自己的 git） | 5–15 分鐘 |

> **不演練「零停機部署」**：CLI 工具沒有 uptime 概念，rollback 即重新 install。

---

## 四、健康度指標（Quantified Metrics）

### 4.1 適用指標（L0 校準）

| 指標 | 合格閾值 | 紅燈閾值 | 觀測頻率 | 來源 |
|------|---------|---------|---------|------|
| CI pipeline 端到端時間 | < 90 秒 | > 180 秒 | 每次 push | 本步驟新增 |
| Domain 層單元測試覆蓋率 | ≥ 80% | < 60% | 每次 push | Step 4 § 三 |
| Domain 層 unit test 執行時間 | < 5 秒 | > 30 秒 | 每次 push | Step 4 § 三 |
| Domain 層 unit test Mock 數量 | 0 | ≥ 3 | 每次新增測試 | Step 4 § 三（同時為 T1.3 升級訊號） |
| Application 層 mock 平均數 | ≤ 1 | ≥ 3 | 每次新增測試 | 本步驟新增 |
| 5 篇 ground-truth PDF Abstract / Conclusion 抽取準確率 | ≥ 90% | < 75% | 每次 Adapter 變動 | Step 4 § 三、Story 1 AC |
| Story 2 figure ↔ caption 1:1 對應 | 100% pass | 任一 fail | 每次 Adapter 變動 | Story 2 AC |
| Story 4 異常 PDF 不中斷批次 | 100% pass | 任一中斷 | 每次 Application 變動 | Story 4 AC |
| 本機端到端單篇 PDF → markdown 時間 | < 10 秒 | > 60 秒 | 每次 release tag | Step 4 § 三 |
| Release 頻率 | ≥ 1 tag / sprint | < 1 tag / 月 | sprint 末 | 本步驟新增 |

### 4.2 不適用指標（L0 明示省略）

| 指標 | 為何不適用 | 升級觸發 |
|------|-----------|---------|
| MTTR（Mean Time To Restore） | CLI 工具無 uptime；改以「重跑批次 < 5 分鐘」作為 user-perceived recovery（Step 4 已聲明） | 工具部署為 daemon / web service |
| SLA uptime（99.9% / 99.99%） | 本機批次，非長駐 service | 同上 |
| Error budget burn rate | 無 SLO 即無 budget | 同上 |
| MTTA（acknowledgement） | 無 on-call / PagerDuty | T1.4 團隊 ≥ 3 人 |
| Lead time for changes（DORA） | 單人專案無 PR review turnaround 可測 | T1.4 |
| Deployment frequency（DORA 精密版） | 用簡化版「release 頻率 ≥ 1 tag / sprint」替代 | T1.5 壽命 ≥ 6 月 |
| Change failure rate（DORA） | 樣本量太小無統計意義（3 個月 ≈ 6 sprint ≈ 6–10 個 tag） | 同上 |

---

## 五、Seed Correction — 對齊 Step 0 DevOps Seed

### Step 0 原始 DevOps Seed

> 單元測試足夠；CI 為 pytest single-job

### Step 5 修正

- **Confirmed（確認 Seed 預測正確）**：
  - 「CI 為 pytest single-job」— 與 § 二 CI 配置一致（單一 `ci.yml`、單 job、單 Python 版本）
  - 「單元測試足夠」— 與 § 一 Test Pyramid 比例一致（Domain + Application 共 85%、Adapter + E2E 共 15%）；無需 Selenium / Playwright 等重型 UI 測試框架
  - 部署策略選 Trunk-based 與 Seed 的輕量基調一致

- **Refined（在 Seed 基礎上補細節）**：
  - Seed 只說「單元測試足夠」，本步驟補上明確比例（Domain 60% / Application 25% / Adapter 10% / E2E 5%）
  - Seed 沒提 pre-commit；本步驟補上「Domain-only pre-commit hook」（< 1 秒，不阻塞 dev loop）
  - Seed 沒提 release 策略；本步驟補上「Tag-based release ≥ 1 / sprint」
  - Seed 沒提健康度指標；本步驟補上 10 條適用指標 + 7 條明示不適用指標

- **Overturned**：無。Step 0 Seed 的輕量基調與 L0 級別完全相容；本步驟僅是 refinement，不推翻任何 Seed 判斷。

> 不需 🔄 SEED CORRECTION 標記（非 overturned；僅 refined）。詳細 diff 應同步寫入 `_seed_corrections.md` § DevOps Seed → step5_devops_strategy.md 區段。

---

## 六、L0 → L1 升級訊號（DevOps 視角）

當下列任一訊號觸發時，本份 `step5_devops_strategy.md` 應重跑並升級至 L1 規格：

| 觸發條件 | L1 規格變化 | 來源 |
|---------|-----------|------|
| 團隊規模 ≥ 2 人 | 引入 PR review turnaround SLO、code owner 機制、PR template | Step 3 § Phase F T1.4 |
| 專案壽命延長至 ≥ 6 個月 | 啟用 Dependabot 細粒度 + SAST（Bandit）+ matrix build（Py 3.10 / 3.11 / 3.12） | Step 3 § Phase F T1.5 |
| Domain unit test 需 mock ≥ 3 | DDD 升 L1 同步觸發；重新切 Bounded Context + Aggregate | Step 3 § Phase F T1.3 |
| 工具被部署成 web service / daemon | 引入 SLA uptime、MTTR、PagerDuty / 值班、blue-green deploy | 新訊號（撞 § 四不適用指標） |
| 5 篇 ground-truth PDF 擴充至 ≥ 50 篇 | 引入 nightly benchmark job + 抽取準確率趨勢圖（不再只看單點 ≥ 90%） | Step 4 § 三 |
| 整合外部系統（Zotero / Obsidian Sync / cloud） | 引入 integration test + secret rotation + OAuth flow test | DDD T2.2 ACL 觸發 |

---

## 七、與其他 Step 的銜接

- **回溯到 Step 4 SDLC**：本步驟以 Step 4 § 三 5 條 L0 baseline 為起點，補上 per-layer test pyramid + CI/CD topology + 部署策略 + 健康度指標擴充版（10 條適用 + 7 條不適用），不重新計算 DoD 閾值。
- **回溯到 Step 4 Interface Contracts**：以 Phase B `PdfReader` Port 作為 Application 層 mock 邊界；以 Phase D error taxonomy 作為 error-path test 之 case enumeration；以 Phase E markdown template 作為 golden file test 之 fixture。
- **承接到 Step 6 Agile（Sprint Plan）**：本步驟之 Test Pyramid 為 sprint backlog 排序提供工程細分依據（Domain 測試先於 Application 先於 Adapter 先於 E2E）；release tag 對應 sprint 末交付物。

---

## 附錄 — Step 5 self-scan 結果

- 所有量化指標均標示來源：
  - CI < 90 秒 / Release 頻率 → 本步驟新增（L0 校準推導）
  - Domain coverage / Mock 數量 / Acceptance accuracy → 沿用 Step 4 § 三（已錨定 `implement.md` § SDLC 基線 + Story AC）
  - 各層比例（60/25/10/5）→ L0 工程實務常見比例 + 對齊「Domain 為 frozen dataclass、mock 集中於 PdfReader 單一 Port」推導
- 所有「不適用」項目都明確說明理由（CLI 工具 / 無 uptime / 無 PR / 樣本太小）並關聯升級訊號
- Knowledge 錨點完整：[[B_pdf_extractor]]、[[P_section_detect]]、[[P_figure_extract]]、[[P_md_format]]、[[P_pdf_layout]]（與 `step0_knowledge_anchors.md` 一致）
- Seed Correction：Confirmed 3 條 / Refined 4 條 / Overturned 0 條 — 與 Step 0 DevOps Seed 完全相容
- 結論：本步驟無新增 `_unsupported_claims.md` 條目

---

## 下一步

→ **Step 6 `implement-agile`**：將本步驟 § 一 Test Pyramid + § 二 CI 觸發矩陣 + § 三 release cadence + § 四指標當作 sprint planning 的工程約束，產出 6 個 sprint 的 backlog 排序與 story point 估算（對齊 Step 0 Agile Seed「6 sprint 完成」）。
