# Knowledge System Migrations

> 對應 `20_Knowledge/BLUEPRINT.md §2.5`(Migration Framework)與 `20_Knowledge/_META.md §9.2 機制 (2)`(演化策略的安全網)。M1.5「能演化」里程碑產出。

當你修改 `_META.md` 的 schema 時(例如 v1.0 → v1.1 重新命名某欄位),既有卡需要升級才能對齊新規則。Migration framework 把這個過程**自動化、可預演、可逆、有備份**。

```
.claude/migrations/
├── README.md                    ← 本文件
├── _card.py                     ← Card class(frontmatter+body 封裝,canonical YAML 序列化)
├── runner.py                    ← 主執行器 CLI
├── 001_initial_schema.py        ← v0.0 → v1.0 baseline migration
├── 002_*.py                     ← 之後依序累積
├── .backup/                     ← 自動備份(每次 apply 一個 timestamp 子目錄)
│   └── 20260505-005144/
│       └── P22_YaRN.md
└── tests/                       ← (M1.5 暫無;之後每個 migration 配 fixture)
```

---

## 1. 四個子指令

```bash
python3 .claude/migrations/runner.py status        # 顯示 KB 各卡的 schema_version 分佈
python3 .claude/migrations/runner.py list          # 列出已註冊的 migrations
python3 .claude/migrations/runner.py forward       # 升級(跑所有適用的 forward)
python3 .claude/migrations/runner.py inverse       # 退回(跑 inverse)
python3 .claude/migrations/runner.py template NUM NAME  # scaffold 新 migration
```

### `status` 範例輸出

```
Schema target: 1.0
Cards loaded:  55 (0 errors)

  1.0               55 cards ✓
```

如果有卡漂移到舊版本:
```
  0.9                1 cards ⚠
  1.0               54 cards ✓
```

### `forward` 與 `inverse` 旗標

```
--dry-run        只預演,不寫檔
--card PATH      只處理單一卡
--to VERSION     指定升/降到的目標版本(預設 forward=當前 _META schema_version,inverse=0.0)
```

範例:

```bash
# 預演把全 KB 升到 1.0
python3 .claude/migrations/runner.py forward --dry-run

# 實際把 P22_YaRN 升到 1.0
python3 .claude/migrations/runner.py forward --card 20_Knowledge/10-Points/P22_YaRN.md

# 把單一卡退到 0.0(用於回測或撤銷)
python3 .claude/migrations/runner.py inverse --card 20_Knowledge/10-Points/P22_YaRN.md --to 0.0
```

每次 `--apply` 都會把舊版本備份到 `.backup/<YYYYMMDD-HHMMSS>/<filename>.md`,失敗時可從備份還原。

---

## 2. 寫一個新的 Migration

### Step 1 — Scaffold

```bash
python3 .claude/migrations/runner.py template 003 split_lineage_field
```

會產生 `003_split_lineage_field.py` 骨架。

### Step 2 — Fill in the 4 required parts

每個 migration 必須 export 5 件東西:

```python
from_version = "1.0"
to_version   = "1.1"
description  = "Split monolithic 'lineage' field into 'inspired_by' + 'inspired_through'"

def applies_to(card) -> bool:
    """Return True if this card needs this migration."""
    return card.frontmatter.get("schema_version") == from_version \
        and "lineage" in card.frontmatter

def forward(card) -> None:
    """Mutate card.frontmatter in place: from_version → to_version."""
    fm = card.frontmatter
    lineage = fm.pop("lineage", "")
    # split + reassign...
    fm["inspired_by"] = parsed_inspired_by
    fm["inspired_through"] = parsed_inspired_through
    fm["schema_version"] = to_version

def inverse(card) -> None:
    """Mutate back: to_version → from_version."""
    fm = card.frontmatter
    fm["lineage"] = f"{fm.pop('inspired_by', '')}; {fm.pop('inspired_through', '')}"
    fm["schema_version"] = from_version
```

### Step 3 — 設計原則(BLUEPRINT.md §2.5)

| 原則 | 意思 |
|---|---|
| 冪等(idempotent) | 重跑無副作用——`applies_to()` 必須在已升級的卡返回 False |
| 可逆(invertible) | `inverse(forward(card))` 應還原原內容(允許 best-effort 不完美) |
| 可預演(dry-run) | 邏輯只能透過 mutate `card.frontmatter` 改卡——runner 控制是否真寫入 |
| 批次與單卡(both) | runner 兩種模式,migration 不需區分 |
| 失敗安全(backed up) | runner 自動備份,migration 只專注變更邏輯 |

### Step 4 — 測試(建議流程)

```bash
# 1. 寫好 003_*.py 後,用 list 確認被發現
python3 .claude/migrations/runner.py list

# 2. dry-run 看會改哪些卡
python3 .claude/migrations/runner.py forward --dry-run --to 1.1

# 3. 在單一測試卡上 apply
python3 .claude/migrations/runner.py forward --card 20_Knowledge/10-Points/P01_Transformer.md

# 4. 跑 inverse 看能不能還原
python3 .claude/migrations/runner.py inverse --card 20_Knowledge/10-Points/P01_Transformer.md --to 1.0

# 5. 用 hooks/validate.py 驗收
python3 .claude/hooks/validate.py 20_Knowledge/10-Points/P01_Transformer.md

# 6. 升級 _META.md 的 schema_version 到 1.1 + 在 CHANGELOG 記錄
```

---

## 3. 與其他元件整合

| 元件 | 整合點 |
|---|---|
| `hooks/validate.py` | 已偵測 schema_version 漂移(W021 warning) |
| `hooks/audit.py` | `schema_drift` 報告項統計需 migration 的卡數 |
| `_META.md §9 演化策略` | 本框架是「機制 (2) Migration scripts」的具體實作 |
| `CHANGELOG.md` | 每個 migration 對應的 _META 版本變更應在這記 |

當 audit 報出 `schema_drift > 0`,跑 `runner.py forward` 即可解決。

---

## 4. 已知限制(M1.5)

- **線性版本鏈**:目前假設 migrations 依序 1→2→3→…,沒支援分支或跳號
- **無 tests/ fixture**:每個 migration 應該配對 test fixture 但 M1.5 暫未實作
- **inverse 是 best-effort**:某些 forward(例如 lossy 合併)無法 100% 還原,使用者要自己評估代價
- **YAML quoting 風格固定**:由 `_card.py` 的 `_yaml_quote` 決定;若卡有特殊 YAML 結構(如 multi-line strings)可能會被改寫
- **不偵測 body 的 schema 改動**:目前只處理 frontmatter;body 中的格式變更需要其他工具(或手動)

詳細的 schema friction 點記錄在 [`20_Knowledge/_LAB.md`](../../20_Knowledge/_LAB.md)。

---

## 5. 為什麼需要這個框架

KB 大到一個程度時(>500 卡),手改全 KB 的 frontmatter 是不可能的。`_META.md` 的演化是必然——每加一個欄位、改一個語意、調一個命名規則,migration 框架就會把這個改動安全推到全 KB。

**沒這個框架** = 動 schema 等於 commit 到一個會破壞所有舊卡的決定 → 不敢動 → KB 僵化。

**有這個框架** = 動 schema 等於寫一個 migration 腳本 + 跑 forward → KB 跟著演化,且任何時候可 inverse 回復。**這是讓 KB 永遠是「活的」而不是「死的」的關鍵**。
