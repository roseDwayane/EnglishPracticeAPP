# Step 1 — User Stories（PDF Reading Notes Extractor）

### Story 1: 從 PDF 抽取 Abstract / Conclusion 段落

**身為** [[B_pdf_extractor]] 之研究者，
**我想要** 系統能自動從 PDF 偵測並抽取 Abstract 與 Conclusion，
**以便於** 跳過手動 copy-paste 步驟、節省每篇 5 分鐘。

#### 驗收條件
**Scenario 1**:
- Given 一份雙欄學術 PDF（IEEE 格式）
- When 觸發抽取
- Then 回傳 abstract_text 與 conclusion_text 兩段 plain text，準確率 ≥ 90%

#### INVEST 評分
| 維度 | 分數 | 理由 |
|---|---|---|
| I (Independent) | 4 | |
| N (Negotiable)  | 4 | |
| V (Valuable)    | 5 | |
| E (Estimable)   | 4 | |
| S (Small)       | 4 | |
| T (Testable)    | 5 | 用 5 篇 ground-truth PDF |

---

### Story 2: 從 PDF 抽取 Figures 與 Caption

**身為** 研究者 [[B_pdf_extractor]],
**我想要** 取得 PDF 內所有 figure 之 PNG 影像與對應 caption,
**以便於** 在筆記中嵌入圖表 [[P_figure_extract]]。

#### 驗收條件
**Scenario 1**:
- Given 一份含 5 張 figure 之 PDF
- When 觸發 figure 抽取
- Then 輸出 5 個 PNG + 5 行 caption，每個 figure 對應一個 caption

#### INVEST 評分
| 維度 | 分數 | 理由 |
|---|---|---|
| I (Independent) | 4 | |
| N (Negotiable)  | 4 | |
| V (Valuable)    | 4 | |
| E (Estimable)   | 3 | figure 偵測 tricky |
| S (Small)       | 4 | |
| T (Testable)    | 4 | |

---

### Story 3: 組裝 Markdown Reading Note

**身為** 研究者 [[B_pdf_extractor]],
**我想要** 將抽取結果組成符合 [[P_md_format]] 4 區塊式 layout 之 markdown,
**以便於** 直接放進 Obsidian vault。

#### 驗收條件
**Scenario 1**:
- Given Story 1, 2 之抽取結果
- When 觸發 markdown 組裝
- Then 輸出含 frontmatter、tags、summary callout、conclusion callout、figures section 之 .md 檔

#### INVEST 評分
| 維度 | 分數 | 理由 |
|---|---|---|
| I (Independent) | 3 | 需 Story 1, 2 |
| N (Negotiable)  | 5 | |
| V (Valuable)    | 5 | |
| E (Estimable)   | 4 | |
| S (Small)       | 5 | |
| T (Testable)    | 5 | |

---

### Story 4: 批次處理整個資料夾

**身為** 研究者 [[B_pdf_extractor]],
**我想要** 一鍵處理整個資料夾的 PDFs,
**以便於** 不必手動每篇執行。

#### 驗收條件
**Scenario 1**:
- Given 一個含 N 篇 PDF 之資料夾
- When 觸發批次
- Then 對應產生 N 份 .md 於指定輸出資料夾，異常 PDF 列入 error log 不中斷批次

#### INVEST 評分
| 維度 | 分數 | 理由 |
|---|---|---|
| I (Independent) | 4 | |
| N (Negotiable)  | 5 | |
| V (Valuable)    | 4 | |
| E (Estimable)   | 5 | |
| S (Small)       | 5 | |
| T (Testable)    | 4 | |
