# Step 0 — 三維需求拆解（PDF Reading Notes Extractor）

## 一、功能需求維度（Functional Requirements）

服務於使用 [[B_pdf_extractor]] 之單一研究者。痛點：手動讀 PDF 並做筆記耗時，跨論文之圖表也難整理。系統提供自動抽取 Abstract / Conclusion / Figures 並組成符合 [[P_md_format]] 之 markdown。

## 二、系統架構維度（System Architecture）

核心邏輯：[[P_section_detect]] 之 section 偵測、[[P_figure_extract]] 之 figure 抽取、[[P_md_format]] 之 markdown 組裝。應用層：批次處理一資料夾的 PDFs。基礎設施：PDF 解析函式庫（pypdfium2 / pdfplumber 待定）、檔案系統 IO。

## 三、工程過程維度（Engineering Process）

完整 SDLC 但極簡：3 個月、單人開發。風險：[[P_pdf_layout]] 雙欄排版偵測準確度。

---

## 2D Intuitive Seeds

### DDD Seed
1 個 Bounded Context: PDF Extraction (derived from [[B_pdf_extractor]])
→ Refined in `step3_ddd_model.md` § Phase B（L0 Sketch；實際劃為 2 個 BC：PDF Extraction + Note Assembly & Batch；詳見 `_seed_corrections.md`）

### DevOps Seed
單元測試足夠；CI 為 pytest single-job
→ Refined in `step5_devops_strategy.md`

### Agile Seed
6 sprint 完成
→ Refined in `step6_sprint_plan.md`
