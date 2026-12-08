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

## Agile Seed → step6_sprint_plan.md

### Step 0 原始 Seed

> 6 sprint 完成

### Step 6 修正

- **Confirmed**：採 Agile sprint-based 規劃；採 2 週 sprint 為單位；總體 3 個月時程上限不變。

- **Refined**：Step 0 預估「6 sprints 完成」 high-balled 了實作 sprint 數量。Step 6 細排後得 **4 個實作 sprints**（8 週），剩餘 ~4 週為前置（hypothesis、Knowledge 錨點、step1-5 規劃、5 篇 ground-truth PDF 採集標註）+ 上線後 buffer（README 補完、Obsidian vault 端整合測試）。若把前置 + 收尾也計成 sprint，總體仍接近 6 sprints；但「實作 sprint」應修正為 **4**。

  | 項目 | Step 0 Seed | Step 6 校準 |
  |------|------------|------------|
  | 實作 sprint 數 | 6 | **4** |
  | Sprint 長度 | 未指定（隱含 2 週） | 2 週（確認） |
  | 總工期 | 12 週 | 8 週實作 + 4 週前置 / 收尾 = 12 週（一致） |
  | Critical path 長度 | 未指定 | 3 環（Story 1/2 → Story 3 → Story 4） |
  | Ceremony 強度 | 未指定 | L0 lightweight（< 1 小時 / sprint ceremony 總時數） |

- **Overturned**：無。Step 0 Seed 僅給粗略 sprint 數估計，未做嚴格承諾；Step 6 為 refinement 而非 overturn。

> 不需 🔄 SEED CORRECTION 標記（非 overturned；僅 refined）。
