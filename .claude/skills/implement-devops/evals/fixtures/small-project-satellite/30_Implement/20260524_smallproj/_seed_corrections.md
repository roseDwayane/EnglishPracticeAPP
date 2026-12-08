# Seed Corrections Log

> 每個 Step 0 的 2D Intuitive Seed 與正式版的差異紀錄。bidirectional 連結。

## DDD Seed → step3_ddd_model.md

### Step 0 原始 Seed

> 1 個 Bounded Context: PDF Extraction (derived from [[B_pdf_extractor]])

### Step 3 修正

- **Confirmed**：核心領域確實圍繞 [[B_pdf_extractor]]，仍是單一 product domain；推薦級別 L0 與 Seed 隱含的輕量基調一致。

- **Refined**：Step 0 預測 1 個 Bounded Context，Step 3 實際劃為 **2 個**：
  1. **PDF 抽取（PDF Extraction）** — Story 1, 2；負責「從 PDF 取結構」
  2. **筆記組裝與批次（Note Assembly & Batch）** — Story 3, 4；負責「序列化 + 批次協調」

  理由：拆開「PDF 結構抽取」與「markdown 序列化 + 批次協調」可避免下游 markdown 規格變動回灌污染 domain object，並對齊 Onion 層 domain ↔ adapter 的天然斷面。Story 1, 2 與 Story 3, 4 之外部相依、失敗模式皆不同（PDF library 解析失敗 vs. 檔案 IO + 序列化錯誤），值得獨立 context。

- **Overturned**：無。Step 0 Seed 並未否認可進一步切分，僅給了最粗粒度的猜測，故 Step 3 屬 refinement 而非 overturn。

### 級別決策摘要

| 項目 | Step 0 Seed 隱含 | Step 3 確認 |
|---|---|---|
| 整體重量級 | 輕（單 BC） | L0 — Sketch（與 Seed 一致） |
| BC 數 | 1 | 2 |
| Aggregate / Glossary / Events | 未指定 | L0 全跳過 |

---

## DevOps Seed → step5_devops_strategy.md

### Step 0 原始 Seed

> 單元測試足夠；CI 為 pytest single-job

### Step 5 修正

- **Confirmed**：
  - 「單元測試足夠」於 **Domain 層**成立：採純單元測試、0 mock、full suite < 5 秒、line coverage ≥ 80%（per [[step4_sdlc_dod.md]] § 三 baseline）。
  - 測試框架以 **pytest** 為核心（包含 Domain pure unit、Application mocked use case、Adapter integration with 5 篇 ground-truth PDF、Framework smoke），與 Seed 一致。

- **Refined**：
  1. Seed 講「CI 為 pytest single-job」，**Step 5 進一步輕量化**：因應 L0 單人 / CLI 工具 / 無遠端 server，連遠端 CI（GitHub Actions / GitLab CI）都省略，改為「pre-commit framework（ruff + 簡易 import 方向檢查）+ 本機 `scripts/check.sh`（ruff + pytest）」的兩層機制。Seed 已隱含對的方向（單一輕量 job），final 設計更貼近 L0 現實。
  2. Seed 未提及 per-Onion-layer 之測試類型差異，**Step 5 補上**：Domain 純單元（0 mock）/ Application mocked（mock `PdfReader` ABC）/ Adapter integration（5 PDF fixture）/ Framework 端到端 smoke。
  3. Seed 未提及部署策略，**Step 5 補上**：明示 Trunk-Based（per `references/cicd_pipeline_patterns.md` Decision Matrix，L0 唯一合適選項）；Blue-Green / Canary / GitFlow 明示為 L0 不適用，並設定 L0 → L1 觸發後改採 Blue-Green 之升級藍圖。
  4. Seed 未處理 DORA Four Key Metrics，**Step 5 補上**：Deploy Frequency / Lead Time / MTTR / Change Failure Rate 皆於 L0 明示「不適用」並錨定理由（無 production deploy / 本機 CLI 無 uptime / 單人無值班），等候 L1 升級觸發後恢復。

- **Overturned**：無。Step 0 Seed 方向正確（單元測試 + 輕量 CI），Step 5 為「再校準至更輕、再補上分層細節」之 refinement，非反轉。

↩️ 反向連結：Step 0 § DevOps Seed 之「→ Refined in `step5_devops_strategy.md`」backlink 已存在於 [[step0_three_dim_decomposition.md]]，本步驟確認其正確指向 § 四「DevOps Seed Correction」。
