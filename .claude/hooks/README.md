# Knowledge System Hooks

> 對應 `20_Knowledge/BLUEPRINT.md §2.2`(Hook 元件規格)。M1「不亂」里程碑產出。

兩個 hook + 兩個共用 Python 邏輯 + audit 報告目錄:

```
.claude/hooks/
├── validate.py             ← on-save validator 核心邏輯(Python)
├── audit.py                ← weekly audit 核心邏輯(Python)
├── on-save-validate.sh     ← validator wrapper(Claude Code PostToolUse 觸發)
├── weekly-audit.sh         ← audit wrapper(scheduled tasks 觸發)
├── audit-reports/          ← 自動產出的週報(YYYY-MM-DD.md)
└── README.md               ← 本文件
```

---

## 1. on-save validator(對應 BLUEPRINT §2.2.1)

**何時觸發**:每次用 Write / Edit 修改 `20_Knowledge/**/*.md` 檔案時。

**設定**:`.claude/settings.local.json` 已配置 `PostToolUse` hook 對 `Write|Edit` matcher。

**檢查項**:

| 代碼 | 嚴重 | 檢查內容 |
|---|---|---|
| `E001` | error | 無 frontmatter 或 YAML 解析失敗 |
| `E002` | error | `type` 不是 valid type |
| `E010` | error | 缺少 type 對應的必填欄位 |
| `E020` | error | `schema_version` 型別錯誤 |
| `W021` | warn | `schema_version` 與 _META 當前版本不符(建議跑 migration) |
| `E030` | error | `status` 值非法 |
| `E031` | error | `claim_type` 值非法(只 Point) |
| `E032` | error | `relation_type` 值非法(只 Line) |
| `E033` | error | `body_role` 值非法(只 Body) |
| `W040` | warn | 檔案不在 KB 內或不在 20_Knowledge/ 下,跳過 type-folder 檢查 |
| `E041` | error | type 與所在資料夾不一致(`type: point` 必須在 `10-Points/`) |
| `E050` | error | `id` 欄位與檔名 stem 不一致 |
| `E060–E062` | error | ASJC 代碼格式錯(必須是 4-digit 整數,1000–9999) |
| `E070–E072` | error | CPC 代碼格式錯(必須符合 `^[A-H]\d{2}[A-Z]\d+(/\d+)?$`) |
| `W080` | warn | wiki-link target 不存在(常見於尚未 promote 的卡) |

**Exit code**:
- `0` — 全 pass(可能有警告,不阻擋存檔)
- `1` — 有 errors(Claude Code 會把訊息呈現給使用者)
- `2` — invocation 問題(降級成 1)

**設計原則**:**錯誤阻擋,警告通報**。dangling wiki-link 是 warning 而非 error,因為 M0 階段我們明知 12+ 個 reference 還沒 promote。M5 promotion subagent 跑完後,大部分 W080 會自動消失。

---

## 2. weekly audit(對應 BLUEPRINT §2.2.2)

**何時觸發**:由 scheduled task 每週一次(可手動 `./weekly-audit.sh` 觸發)。

**6 個檢查項**:

| 項目 | 內容 |
|---|---|
| `orphans` | 沒被任何卡引用的 Point(M0 早期常見:孤立的點需要連入網絡) |
| `duplicates` | 同 (source, year) 的 Point(常見於不小心建兩張 Llama 卡) |
| `stale` | `status: wip` 且 `updated > 6 個月`(該決定是 stable 還是 deprecate) |
| `rare_tags` | 自由 vocab 中出現 <3 次的 tag(consolidate 候選) |
| `promotion_candidates` | `10_Research/*/notes/knowledge_system/10-Points/*.md` 中尚未進 `20_Knowledge/10-Points/` 的卡 |
| `schema_drift` | 卡的 `schema_version` 與 _META 當前不符(該跑 migration) |

**輸出**:`audit-reports/<YYYY-MM-DD>.md`(markdown)或 `<YYYY-MM-DD>.json`(`--json`)。

**對應的長期 Action**:
- orphan → 找線連入(D / A / E 卡建立連結)
- duplicate → 合併卡 + bump schema_version
- stale → 決定升 stable 或 deprecate
- rare_tags → consolidate(M6 工具會半自動)
- promotion → 由 M5 subagent 自動 promote
- schema_drift → 跑 `.claude/migrations/runner.py`(M1.5 還沒實作,目前手改)

---

## 3. 手動操作

```bash
# 驗證單一檔案
python3 .claude/hooks/validate.py 20_Knowledge/10-Points/P01_Transformer.md

# 驗證全部 KB(跳過 templates)
python3 .claude/hooks/validate.py --all --quiet

# 驗證全部含 templates(會大量 false positive)
python3 .claude/hooks/validate.py --all --include-templates

# 跑 audit + 寫報告
./.claude/hooks/weekly-audit.sh

# 跑 audit + 立即印到 stdout
./.claude/hooks/weekly-audit.sh --stdout

# Audit 輸出 JSON 給 MCP / 其他工具吃
python3 .claude/hooks/audit.py --json
```

---

## 4. Hook 觸發機制(Claude Code PostToolUse)

`.claude/settings.local.json` 配置:

```json
{
  "hooks": {
    "PostToolUse": [
      {
        "matcher": "Write|Edit",
        "hooks": [
          {
            "type": "command",
            "command": "$CLAUDE_PROJECT_DIR/.claude/hooks/on-save-validate.sh"
          }
        ]
      }
    ]
  }
}
```

Claude Code 在每次 Write / Edit 完成後,會把 hook event(JSON)從 stdin 送進 `on-save-validate.sh`。Wrapper 解析 `tool_input.file_path`,過濾掉非 `20_Knowledge/` 或 `00-Templates/` 的檔案,呼叫 `validate.py`。

**注意**:本 wrapper 是給 Claude Code 用的,Cowork mode(本對話)的 Write/Edit **不會**觸發這個 hook。Cowork 環境下需要手動跑 `validate.py`。

---

## 5. 性能基準(M1 完工驗收)

`validate.py` 對單一檔案 <0.05 秒,遠低於 BLUEPRINT「5 秒內」要求。
全 KB(9 卡)<0.4 秒。
Audit 全 KB 掃描 + Research 比對 <1 秒。

---

## 6. 已知限制

- **`schema_version` 漂移目前是 warning 而非 error**:M1.5 migration framework 上線後可選擇升級成 error
- **跨 KB 引用無法區分**:目前所有 dangling links 都是 W080,不分「外部 KB」vs「真的錯字」
- **`stale` 檢測按月計算**:沒考慮專案級的 freeze 期(例如休假兩個月)

詳細的 schema friction 點記錄在 [`20_Knowledge/_LAB.md`](../../20_Knowledge/_LAB.md)。
