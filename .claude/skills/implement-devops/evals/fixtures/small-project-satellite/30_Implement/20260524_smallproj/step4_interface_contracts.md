# Step 4 — Interface & Contract Design（PDF Reading Notes Extractor）

> **目的**：將 Step 2（Onion 4 層）與 Step 3（2 個 Bounded Context，L0 Sketch）的設計，凝結成可作為 Step 5（DevOps / 測試策略）與實作合約的具體型別與函式簽章。
> **級別對齊**：L0 — 僅產出最薄合約（型別 + 函式簽章 + 錯誤模式），不引入 Repository ABC、Domain Event、Aggregate 不變量規格（Step 3 已說明 L0 跳過）。
> **語言**：Python 3.11+（與 pypdfium2 / pdfplumber 對齊）。

---

## Phase A — Domain Types（純資料合約）

> 對應 Step 2 之 `domain/*.py`。皆為 immutable dataclass / `frozen=True`；不持有 IO 行為。

### A.1 `PaperSection`（[[P_section_detect]]）

```python
# domain/paper_section.py
from dataclasses import dataclass
from typing import Literal

SectionKind = Literal["abstract", "conclusion"]

@dataclass(frozen=True)
class PaperSection:
    kind: SectionKind          # "abstract" | "conclusion"
    text: str                  # plain text，已去除 hyphenation / column 串接
    page_start: int            # 1-indexed
    page_end: int              # 1-indexed, inclusive
    confidence: float          # 0.0–1.0，雙欄排版偵測信心度
```

**不變量（informal，L0 不寫測試契約檔）**：
- `text` 非空字串
- `page_start ≤ page_end`
- `0.0 ≤ confidence ≤ 1.0`

### A.2 `FigureItem`（[[P_figure_extract]]）

```python
# domain/figure_item.py
from dataclasses import dataclass
from pathlib import Path

@dataclass(frozen=True)
class FigureItem:
    index: int                 # 1-indexed within the paper
    caption: str               # 已 trim、單行 plain text
    image_path: Path           # PNG 落地後之絕對路徑
    page: int                  # figure 所在頁，1-indexed
    width_px: int
    height_px: int
```

**不變量**：
- `index ≥ 1`
- `image_path.suffix == ".png"`，且檔案存在（由 Adapter 保證）
- `caption` 可為空字串（PDF 無 caption 時），但欄位必填

### A.3 `ReadingNote`（[[P_md_format]]）

```python
# domain/reading_note.py
from dataclasses import dataclass
from typing import Sequence

@dataclass(frozen=True)
class ReadingNote:
    source_pdf: Path           # 原始 PDF 絕對路徑
    title: str                 # frontmatter title（從 PDF metadata 或檔名 fallback）
    tags: tuple[str, ...]      # frontmatter tags
    abstract: PaperSection     # kind == "abstract"
    conclusion: PaperSection   # kind == "conclusion"
    figures: tuple[FigureItem, ...]   # 依 index 升冪
```

**不變量**：
- `abstract.kind == "abstract"` 且 `conclusion.kind == "conclusion"`
- `figures` 依 `index` 嚴格遞增、無重複
- `tags` 不可含空白或 `#`（Obsidian 規則）

---

## Phase B — Use Case Contracts（Application 層）

> 對應 Step 2 之 `usecase/*.py`。每個 use case 為純函式或薄類別；外部相依以 abstract interface 注入。

### B.1 `PdfReader`（抽象 Port）

```python
# usecase/abstract_reader.py
from abc import ABC, abstractmethod
from pathlib import Path
from typing import Sequence

class PdfReader(ABC):
    """Application 層之 Port。Adapter（pypdfium / pdfplumber）實作之。"""

    @abstractmethod
    def read_sections(self, pdf: Path) -> tuple[PaperSection, PaperSection]:
        """回傳 (abstract, conclusion)。偵測失敗時 raise SectionNotFound。"""

    @abstractmethod
    def read_figures(self, pdf: Path, out_dir: Path) -> Sequence[FigureItem]:
        """抽取所有 figure 並落地 PNG 至 out_dir。無 figure 則回空 sequence。"""
```

### B.2 `extract_paper`（Bounded Context 1：PDF Extraction）

```python
# usecase/extract_paper.py
def extract_paper(
    pdf: Path,
    image_out_dir: Path,
    reader: PdfReader,
) -> tuple[PaperSection, PaperSection, Sequence[FigureItem]]:
    """單篇 PDF → 結構化 domain objects。不負責 markdown 序列化。

    Raises:
        SectionNotFound: abstract 或 conclusion 偵測失敗
        FigureExtractError: figure 影像落地失敗
        PdfReadError: pypdfium2 / pdfplumber 開檔失敗
    """
```

**對應 Story**：Story 1, Story 2
**Knowledge 錨點**：[[P_section_detect]], [[P_figure_extract]], [[P_pdf_layout]]

### B.3 `assemble_note`（Bounded Context 2：Note Assembly & Batch）

```python
# usecase/assemble_note.py
def assemble_note(
    source_pdf: Path,
    abstract: PaperSection,
    conclusion: PaperSection,
    figures: Sequence[FigureItem],
    tags: Sequence[str] = (),
) -> ReadingNote:
    """純函式：domain objects → ReadingNote。不做 IO。"""
```

**對應 Story**：Story 3
**Knowledge 錨點**：[[P_md_format]]

### B.4 `batch_process`（Bounded Context 2：Note Assembly & Batch）

```python
# usecase/batch_process.py
from dataclasses import dataclass

@dataclass(frozen=True)
class BatchResult:
    succeeded: tuple[Path, ...]       # 成功輸出之 .md 路徑
    failed: tuple[tuple[Path, str], ...]   # (失敗的 pdf, error message)

def batch_process(
    pdf_dir: Path,
    out_dir: Path,
    reader: PdfReader,
    writer: "MarkdownWriter",
) -> BatchResult:
    """遍歷 pdf_dir 之 *.pdf → 對應產生 .md 至 out_dir。
    單篇失敗記入 BatchResult.failed 不中斷批次（Story 4 AC）。
    """
```

**對應 Story**：Story 4
**Knowledge 錨點**：[[B_pdf_extractor]]

---

## Phase C — Adapter Contracts（Interface Adapters 層）

### C.1 `PypdfiumReader`（`PdfReader` 之具體實作）

```python
# adapter/pypdfium_reader.py
class PypdfiumReader(PdfReader):
    """以 pypdfium2 抽 figure，輔以 pdfplumber 拿純文字與 layout。"""

    def __init__(self, two_column_threshold: float = 0.55) -> None: ...
    # two_column_threshold 對應 [[P_pdf_layout]] 雙欄判定參數
```

### C.2 `MarkdownWriter`（檔案輸出）

```python
# adapter/markdown_writer.py
from typing import Protocol

class MarkdownWriter(Protocol):
    def write(self, note: ReadingNote, out_path: Path) -> Path:
        """ReadingNote → 符合 [[P_md_format]] 4 區塊 layout 之 .md 檔。
        回傳寫入後之路徑（絕對）。"""
```

> 採 `Protocol` 而非 ABC：L0 階段允許 duck-typing，避免額外繼承樹。

---

## Phase D — Error Taxonomy（錯誤合約）

> 統一在 `domain/errors.py`，所有 use case 與 adapter 共用同一棵例外樹。

```python
# domain/errors.py
class PdfExtractError(Exception):
    """Root：所有抽取相關錯誤之共同祖先。"""

class PdfReadError(PdfExtractError):
    """無法開啟 / 解析 PDF（壞檔、加密、密碼錯誤）。"""

class SectionNotFound(PdfExtractError):
    """abstract 或 conclusion 在 PDF 內找不到。"""
    def __init__(self, kind: SectionKind, pdf: Path) -> None: ...

class FigureExtractError(PdfExtractError):
    """figure PNG 落地失敗或 caption 解析失敗。"""

class NoteAssemblyError(PdfExtractError):
    """ReadingNote 不變量違反（不應在執行期發生，視為 bug）。"""
```

**Story 4 批次層**：catch `PdfExtractError` → 寫入 `BatchResult.failed`，**不可** catch `BaseException`（避免吞掉 KeyboardInterrupt / MemoryError）。

---

## Phase E — Markdown 輸出格式合約（[[P_md_format]]）

> 對應 Story 3 AC。以 frozen template 確保所有筆記 layout 一致。

```text
---
title: "{title}"
source: "{source_pdf}"
tags: [{tags|csv}]
extracted_at: "{ISO8601}"
---

> [!summary] Abstract
> {abstract.text}

> [!conclusion] Conclusion
> {conclusion.text}

## Figures

### Figure {n}
![[{figure.image_path.name}]]
{figure.caption}
```

**驗證點（將於 Step 5 之 unit test 落地）**：
- frontmatter 4 個欄位齊備（title / source / tags / extracted_at）
- summary、conclusion 兩個 callout 存在且非空
- figure section 數量 == `len(note.figures)`

---

## Phase F — 與 Step 3 Bounded Context 的對齊檢核

| BC | 涉及 Domain Type | 涉及 Use Case | 涉及 Adapter |
|---|---|---|---|
| BC1 PDF Extraction | PaperSection, FigureItem | `extract_paper`, `PdfReader` | `PypdfiumReader` |
| BC2 Note Assembly & Batch | ReadingNote | `assemble_note`, `batch_process` | `MarkdownWriter` |

- **跨 BC 流向**：BC1 之輸出（`PaperSection`, `FigureItem`）作為純資料 DTO 餵入 BC2 `assemble_note`，無共享可變狀態 → 與 Step 3 「同步線性呼叫 BC1 → BC2」一致。
- **依賴方向**：BC2 依賴 BC1 之 domain type；BC1 不知道 `ReadingNote` 存在 → 符合 Step 2 Onion 依賴法則。

---

## Phase G — L0 規模下的故意省略（Intentional Omissions）

依 Step 3 § Phase F Evolution Triggers，本步驟同步聲明：

| 省略項目 | 為何 L0 不做 | 升級觸發 |
|---|---|---|
| Repository ABC + ORM 對應 | 無持久化需求（PDF 為唯讀 input、Markdown 為一次性輸出）| 若日後加入 reading note 版本管理 / 增量更新 → 升 L1 |
| Aggregate Root 不變量規格檔 | dataclass `frozen=True` + use case 入口檢查已足 | T1.3 測試脆弱（需 mock ≥3 協作者）|
| Pydantic / JSON Schema 對外 schema 文件 | 無外部消費者（CLI 自用）| 若包成 library 或 API 服務 → 升 L1 |
| Domain Event 型別 | 同步線性呼叫，不需事件 | T2.1 出現非同步通知需求 |
| OpenAPI / gRPC IDL | 不對外暴露網路介面 | T2.5 拆微服務 |

---

## 附錄 — Step 4 self-scan 結果

- 所有 domain type 與 use case 均錨定至 Step 1 user story + Step 3 Bounded Context；無孤兒型別。
- Knowledge 錨點覆蓋：[[B_pdf_extractor]], [[P_section_detect]], [[P_figure_extract]], [[P_md_format]], [[P_pdf_layout]] — 與 `step0_knowledge_anchors.md` 完全一致。
- 未引入任何 L1+ 重型機具（Repository / Aggregate spec / Event / Context Map / ACL）— 與 Step 3 推薦級別 L0 嚴格對齊。
- 結論：本步驟無新增 `_unsupported_claims.md` 條目。

---

## 下一步銜接

- **Step 5（DevOps / 測試策略）**：以本步驟之 `PdfReader` Port 作為 unit test 之 mock 邊界；以 Phase D 之 error taxonomy 作為 error path test 之 case enumeration；以 Phase E 之 markdown template 作為 golden file test 之比對基準。
- **Step 6（Sprint Plan）**：4 個 user story 對應 4 個合約簇（A.1–A.3 / B.2 / B.3 / B.4），可直接用作 sprint backlog 之工程細分依據。
