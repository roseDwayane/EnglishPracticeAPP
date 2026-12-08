# Step 2 — Architecture Layers（PDF Reading Notes Extractor）

> **Primary Framework**: pypdfium2 + pdfplumber

## 一、Onion 4 層對應

| 洋蔥層 | 對應 | 範例 module 命名 |
|---|---|---|
| Entities / Domain | 純資料類別 (PaperSection [[P_section_detect]], FigureItem [[P_figure_extract]], ReadingNote [[P_md_format]]) | `domain/paper_section.py`, `domain/figure_item.py`, `domain/reading_note.py` |
| Use Cases / Application | extract_paper(pdf) → ReadingNote 之 use case + abstract PdfReader interface | `usecase/extract_paper.py`, `usecase/abstract_reader.py` |
| Interface Adapters | pypdfium2 / pdfplumber wrapper、figure PNG writer、Markdown serializer | `adapter/pypdfium_reader.py`, `adapter/markdown_writer.py` |
| Frameworks & Drivers | pypdfium2、pdfplumber、檔案系統 | `infra/pypdfium_impl.py` |

## 二、衝突點

- pdfplumber 之 `Page` 物件兼具 raw page data + 解析方法 — Adapter 包裝後僅輸出純資料給 Domain
