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
