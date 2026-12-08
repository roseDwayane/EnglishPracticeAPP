---
schema_version: "1.0"
type: meta
name: Knowledge System — Tooling Blueprint
description: 支撐 design_constitution.md 的工具鏈施工藍圖。定義 Skill / Hook / MCP / Subagent / Migration 五元件、放置位置、里程碑(M0-M6 含 M1.5)、驗收標準與變更控制。
status: stable
created: 2026-05-04
updated: 2026-05-18
upstream_from: LargeEEGModel_UnifiedArch/10_Knowledge/BLUEPRINT.md
promoted_at: 2026-05-18
---

# 知識系統工具鏈施工藍圖

> **本檔是 `knowledge-system-builder` skill 的 reference**，源自 LEM 衛星專案 `10_Knowledge/BLUEPRINT.md` 的實戰沉澱。
>
> 本文件描述支撐 [`design_constitution.md`](./design_constitution.md) 所定義之知識系統的工具鏈建構計畫。
> **設計哲學**:Skill 教怎麼做、Hook 做完整驗收、MCP 給做的能力、Subagent 把重活包起來保護 main context。
> **建構原則**:**先建驗收線,再開生產線**——Skill + Hook 為先,MCP + Subagent 在後。

---

## 1. 五元件職責劃分

| 元件 | 職責 | 放置 |
|---|---|---|
| **Skill** | 教怎麼做(知識) | `.claude/skills/knowledge-system-builder/` |
| **Hook** | 做完整驗收(自動驗證) | `.claude/hooks/` |
| **MCP** | 給做的能力(原子操作) | `.claude/mcp/knowledge-system/` |
| **Subagent** | 把重活包起來(高 token 流水線) | `.claude/agents/` |
| **Migration** | 讓系統能演化(schema 升級安全網) | `.claude/migrations/` |

**所有元件源碼放在 `.claude/` 下**(本專案的決策)。

---

## 2. 元件規格

### 2.1 Skill — `knowledge-system-builder`(已存在 v1,M0 擴張)

**位置**:`.claude/skills/knowledge-system-builder/`

**v1 現況**:`SKILL.md` 已涵蓋四層架構核心定義 + 「標題=名詞、副標題=主張」附加準則。

**M0 擴張內容**:
- 加 reference link 到 `20_Knowledge/_META.md`(避免重複維護真相)
- 加 Frontmatter canonical schema(完整版,引自 `_META.md`)
- 加 ASJC / CPC / custom tag 三層使用指引 + 常用代碼對照表
- 加 6 種關係的判定流程圖(decision tree:該 frontmatter 還是獨立卡?)
- 加 Plane 升格規則(何時把 Point 集合升格成 Plane?)
- 加 Body 兩種角色判別(descriptive vs prescriptive)
- 加 三種使用模式(Reader / Ideator / Writer)的提問範本

**新增子目錄**:
```
.claude/skills/knowledge-system-builder/
├── SKILL.md                    ← 主文件(M0 擴張)
├── templates/                  ← 卡片骨架(M0 寫,鏡像到 20_Knowledge/00-Templates/)
│   ├── point.md
│   ├── line_debate.md
│   ├── line_evolution.md
│   ├── line_analogy.md
│   ├── line_causal.md          ← 因果獨立卡(罕用但存在)
│   ├── plane.md
│   ├── body_descriptive.md
│   ├── body_prescriptive.md
│   ├── moc_static.md
│   └── moc_adhoc.md
├── reference/                  ← 查表(M0 寫一部分,M1 補完)
│   ├── asjc_codes.md           ← Scopus ASJC 4-digit 代碼
│   ├── cpc_common.md           ← CPC 常用代碼
│   └── relation_decision_tree.md
└── examples/                   ← 樣本卡(M0 從現有 LLM KB 抽 3 張)
    ├── example_point.md
    ├── example_plane.md
    └── example_body.md
```

### 2.2 Hook — Validators

**位置**:`.claude/hooks/`

**兩個 hook**:

#### 2.2.1 `on-save validator`(every save trigger)

```
.claude/hooks/on-save-validate.sh
```

**檢查項**:
1. Frontmatter 必填欄位完整?(對照 `_META.md` §2.1 schema)
2. `type` 與所在資料夾一致?(`type: point` 必須在 `10-Points/`)
3. wiki-link 全部解得開?
4. ASJC 代碼合法?(對照 `reference/asjc_codes.md`)
5. CPC 代碼格式正確?(`^[A-H]\d{2}[A-Z]\d+(/\d+)?$`)
6. ID 與檔名一致?

**錯誤行為**:輸出警告但不阻止存檔(避免打斷思路);累積 5 個未修錯誤時提示集中修。

#### 2.2.2 `weekly audit`(scheduled)

```
.claude/hooks/weekly-audit.sh
```

**檢查項**:
1. **孤立卡**:沒被任何 Plane / Line 引用的 Point
2. **重複卡**:同一篇論文兩張 Point(同 `source` + `year`)
3. **過期卡**:`updated` > 6 個月且 `status: wip`
4. **Vocabulary cleanup 提示**:出現頻率 < 3 的 custom tag
5. **Promotion candidate**:`10_Research/*/notes/` 中已成熟可 promote 的內容

**輸出**:`.claude/hooks/audit-reports/<YYYY-MM-DD>.md` 週報

### 2.3 MCP — `knowledge-system` server

**位置**:`.claude/mcp/knowledge-system/`

**6 個核心 tool**:

| Tool | Signature | 用途 |
|---|---|---|
| `create_point` | `(source, year, claim, ...) → path` | 從基本欄位生成完整 .md |
| `create_line` | `(type, endpoints, ...) → path` | D/E/A/L/H/Dep 對應模板 |
| `create_plane` | `(member_points, ...) → path` | 5 個診斷問題框架 |
| `create_body` | `(role, modules, ...) → path` | descriptive / prescriptive 模板 |
| `link` | `(from, to, relation_type, [bidirectional]) → updates` | 加 wiki-link + 同步 frontmatter |
| `query` | `(filters: {asjc, cpc, tag, domain, status, ...}) → results` | faceted 查詢 |
| `validate` | `(path) → errors[]` | 同 on-save hook |
| `audit` | `() → report` | 同 weekly hook |
| `suggest_relations` | `(point_id) → suggestions[]` | LLM 從既有卡找連結建議 |

**實作**:Python + MCP SDK,單一 server file;backed by 20_Knowledge/ 目錄掃描 + frontmatter 解析。

### 2.4 Subagent — Pipelines

**位置**:`.claude/agents/`

| Subagent | 觸發條件 | 輸入 | 輸出 |
|---|---|---|---|
| `paper-to-point` | 餵 PDF | 一篇論文 | 1-3 張 Point .md 草稿(填好 6 欄位 + 5 個建議連結) |
| `research-to-knowledge` | 週期跑 | `10_Research/*/notes/` | promotion PR 至 20_Knowledge/ |
| `reader` | 閱讀模式 prompt | 問題或主題 | ad-hoc MOC at `20_Knowledge/_MOC/_adhoc/` |
| `ideator` | 靈感模式 prompt | 粗糙靈感 | structured draft at `50_Output/Drafts/` |
| `writer` | 輸出模式 prompt | 目標 artifact 類型 + 主題 | 對應 `50_Output/<type>/` 的草稿 |

**設計原則**:每個 subagent 有獨立 context,主對話只接收 summary,不被原始材料污染。

### 2.5 Migration Framework — Schema 升級安全網

**位置**:`.claude/migrations/`

**對應**:`_META.md §9 演化策略`(本框架是該節「機制 (2)」的具體實作)

**目錄結構**:
```
.claude/migrations/
├── README.md                       ← migration 撰寫規範
├── runner.py                       ← 主執行器(支援 --dry-run / --forward / --inverse)
├── 001_initial_schema.py           ← v1.0 noop migration(基線,只驗證不改)
├── 002_<from_version>_to_<to>.py   ← 之後依序累積
└── tests/                          ← 每個 migration 配 test fixture
    ├── 001_test/
    └── 002_test/
```

**設計原則**:

1. **冪等**:重複執行無副作用(已升級的卡會被略過)
2. **可逆**:每個 forward 配對 inverse(可從 vX.Z 退回 vX.Y)
3. **可預演**:`runner.py --dry-run` 顯示會改動哪些檔案但不寫
4. **批次與單卡皆可**:可對單一卡跑 migration,也可全 KB 掃過
5. **失敗安全**:每張卡 migrate 前先備份到 `.claude/migrations/.backup/<timestamp>/`

**典型 migration 結構**:

```python
# .claude/migrations/002_rename_lineage_to_inspired_by.py
from_version = "1.0"
to_version = "1.1"
description = "Rename frontmatter field 'lineage' → 'inspired_by'"

def applies_to(card):
    """Return True if this card needs this migration."""
    return card.frontmatter.get("schema_version") == from_version \
        and "lineage" in card.frontmatter

def forward(card):
    """從 v1.0 升到 v1.1"""
    card.frontmatter["inspired_by"] = card.frontmatter.pop("lineage")
    card.frontmatter["schema_version"] = to_version
    return card

def inverse(card):
    """從 v1.1 退回 v1.0"""
    card.frontmatter["lineage"] = card.frontmatter.pop("inspired_by")
    card.frontmatter["schema_version"] = from_version
    return card
```

**整合**:

- **M1 hook** 的 `on-save validator` 檢查 `schema_version` 是否與 `_META.md` 當前版本相容
- **M1 hook** 的 `weekly audit` 偵測「卡的 `schema_version` 落後 _META 兩個 minor 版本以上」並提示跑 migration
- **M2 MCP** 的 `validate` 共用同一個 schema 檢查邏輯
- **CHANGELOG.md** 記錄每個 migration 對應的 _META 版本變更

---

## 3. 里程碑與建構順序

> **核心原則**:先建驗收線(Skill + Hook),再開生產線(MCP + Subagent)。

| 里程碑 | 內容 | 完成標準 | 預估工時 |
|---|---|---|---|
| **M0:能用** | Skill 擴張 + 10 份 templates + 頂層目錄 + `_META.md` + `BLUEPRINT.md` + `CHANGELOG.md` + `_LAB.md` | 可手動建一張完整 Point 卡,通過所有欄位定義 | 半天 |
| **M1:不亂** | on-save validator + weekly audit hook + ASJC/CPC reference 表 | 故意造 broken link / 缺欄位 / `schema_version` 不對,5 秒內報出 | 1 天 |
| **M1.5:能演化** | `.claude/migrations/` 框架 + `runner.py` + `001_initial_schema.py` baseline | 跑 `runner.py --dry-run` 不出錯;故意改一張卡的 `schema_version` 為 `"0.9"`,audit 偵測到 | 1 天 |
| **M2:能擴張** | MCP 6 個 core tool 上線 | `create_point` / `link` / `query` 可用,生產速度 5×↑ | 2-3 天 |
| **M3:能吸收** | `paper-to-point` subagent | 一篇 PDF → 1-3 張卡草稿,通過 validator | 2 天 |
| **M4a:能閱讀** | `reader` subagent | 一個問題 → 完整 ad-hoc MOC | 1 天 |
| **M4b:能發想** | `ideator` subagent | 一個靈感 → KB 撐起的結構化 draft | 1.5 天 |
| **M4c:能輸出** | `writer` subagent(支援 paper / proposal / patent / book / talk 五種) | 五種 artifact 各跑一次,輸出可用 | 2-3 天 |
| **M5:能整合** | `research-to-knowledge` promotion subagent | 自動 PR 10_Research/ 中熟成內容到 20_Knowledge/ | 2 天 |
| **M6:能整理** | Vocabulary consolidation 工具(半自動 tag 合併,可觸發 _META schema bump + migration) | 跑一次 audit,提示 5+ 個 tag 合併建議,執行後產出對應 migration script | 1 天 |

**總計**:約 2.5–3 週工程。**M0 半天就能讓系統開始運轉**;後面每個里程碑可獨立發布,延期不影響前面。

### 建構順序的依賴鏈

```
M0 (Skill+Templates+Folders+_META+BLUEPRINT+CHANGELOG+_LAB)
   │
   ▼
M1 (Hooks: validate + audit)
   │
   ▼
M1.5 (Migration framework: runner + 001 baseline)
   │
   ▼
M2 (MCP: create/link/query/validate)
   │
   ├─────▶ M3 (paper→point)  ───┐
   │                            │
   ├─────▶ M4a (reader)  ───────┤
   │                            ├──▶ M5 (research→knowledge)
   ├─────▶ M4b (ideator) ───────┤
   │                            │
   └─────▶ M4c (writer)  ───────┤
                                ▼
                              M6 (vocab consolidation
                                   → triggers migrations)
```

M3 / M4a-c 彼此獨立,可並行或按需要排序。

---

## 4. 驗收標準

| 里程碑 | 驗收測試 |
|---|---|
| M0 | 30 分鐘內手動建一張完整 Point 卡,所有欄位填齊(含 `schema_version`) |
| M1 | 故意造 broken link / 缺欄位 / `schema_version` 不對,validator 5 秒內報出;跑 audit 產出有意義的 report |
| M1.5 | 跑 `runner.py --dry-run` 不出錯;手動把一張卡的 `schema_version` 改為 `"0.9"`,audit 偵測到並建議跑 migration |
| M2 | 用 MCP `create_point` + `link`,5 分鐘內建一張完整卡 + 3 條連結 |
| M3 | 餵一篇 50-page PDF,subagent 在 5 分鐘內回傳 1-3 張卡草稿,frontmatter 全通過 validator |
| M4a | 「給我 RLVR 學習路徑」→ 回傳 5-10 張卡的拓樸排序 MOC |
| M4b | 「EEG × State-Space Model + self-distillation」→ 回傳 KB-supported draft,引用 ≥10 張卡 |
| M4c | 五種 artifact 各跑一次典型 prompt,輸出格式正確、引用清單完整 |
| M5 | 跑一次 promotion subagent,自動 PR ≥1 條 promotion candidate |
| M6 | Audit 報告提示 ≥5 個 tag 合併建議,執行後產出 migration script,跑通 |

---

## 5. 風險與開放議題

### 5.1 已知風險

| 風險 | 影響 | 緩解 |
|---|---|---|
| ASJC 完整代碼表取得 | M1 validator 無法查驗 | M1 先用常用 30 個代碼;M6 完整匯入 |
| CPC 階層查詢 | 使用者填代碼困難 | M2 MCP 加 `lookup_cpc(keyword)` 工具 |
| Subagent context 壓力 | 50-page PDF 可能爆量 | M3 採分段處理 + summary chaining |
| Promotion 標準主觀 | M5 自動化容易誤判 | promotion 始終以 PR 形式,不直接 commit |
| Vocabulary drift | 早期 tag 太亂日後難收 | M1 audit hook 早期就提示;M6 半自動工具 |

### 5.2 開放議題

- 三種使用模式之外是否有第四種?**教學模式**(把某 Plane 講給某受眾聽)、**反思模式**(對某 Body 的自我評估)?
- Body 的 prescriptive 卡(B99)該不該也對應到 `50_Output/Proposals/`?
- 跨 vault sync(多裝置)的策略——是用 Obsidian Sync 還是 git?
- 是否需要 `50_Output/Drafts/` 升級成 `50_Output/<type>` 的自動 promotion 機制?

### 5.3 預留擴張點

- **第五層架構**:某些領域(如哲學)四層不夠,可能需要「**域(Universe)**」層作為跨領域元結構容器
- **多語系支援**:目前中英混合,未來大量自動化時可能需要強制單語的子集
- **版本控制**:卡片大改寫時的 audit trail(目前靠 git;之後可在 frontmatter 加 `revision_log`)

---

## 6. 變更控制

本藍圖的修改採用 [`design_constitution.md §9 演化策略`](./design_constitution.md#9-演化策略schema-evolution-policy) 定義的紀律階梯。本節是該策略對 BLUEPRINT 的具體化。

### 6.1 對 BLUEPRINT 的修改類型

| 類型 | 例子 | 儀式 |
|---|---|---|
| **里程碑調整** | 改 M3 預估工時、合併 M4b/M4c、補完成標準 | 直接改 + `CHANGELOG.md` 記一行 |
| **元件規格調整** | MCP 增刪 tool、Subagent 拆分、Hook 增加檢查項 | 改 BLUEPRINT + 評估對既有實作的影響 + `CHANGELOG.md` |
| **元件職責調整** | Hook 跟 MCP 邊界重劃、Skill 把某能力外包給 MCP | 走完整紀律階梯(冷卻期 + 完整影響評估) |
| **新增第六元件** | 加 GUI / Dashboard / Editor | 結構型,需先進 `_LAB.md` 冷卻 ≥2 週,再升級至 `_META.md §10 開放議題` |

### 6.2 標準工作流程(對應 `_META §9.5` 的 _LAB → _META 畢業流程)

1. **想到改動** → 先寫進 `_LAB.md` 對應段落
2. **冷卻 ≥2 週**(裝飾型 / 里程碑微調可豁免)→ 仍認為有效則升級
3. **判斷改動類型** → 對照 §6.1 選對應儀式
4. **撰寫提案** → 升級到 `_META.md §10 開放議題`
5. **評估回溯影響** → 既有卡片 / Skill / Hook / MCP / Subagent / Migration 五元件
6. **執行修改** → 改 `BLUEPRINT.md`
7. **寫 migration**(若涉及 schema 變動)→ `.claude/migrations/00x_*.py`,含 forward/inverse/test
8. **更新 `CHANGELOG.md`** → 紀錄改動類型、影響、migration 是否執行
9. **跑驗收** → audit + 既有元件回歸測試
10. **從 `_LAB.md` 「待孵化」段移到「已畢業」段**

### 6.3 回溯影響評估清單(checklist)

修改 BLUEPRINT 之前,逐一檢查:

- [ ] 既有 `20_Knowledge/` 下卡片是否需 migrate?(若是,寫 migration script)
- [ ] `.claude/skills/knowledge-system-builder/SKILL.md` 是否需更新?(模板/規則改變時)
- [ ] `.claude/hooks/*.sh` 是否需更新?(validator 規則改變時)
- [ ] `.claude/mcp/knowledge-system/` 是否需改 tool signature?
- [ ] `.claude/agents/*.md` 是否需更新 prompt 或流程?
- [ ] `20_Knowledge/00-Templates/*.md` 是否需重生成?
- [ ] `50_Output/` 既有產物是否引用了會變動的 KB 卡?

---

> **修訂歷史**
>
> - 2026-05-04 v1.0 初版定稿(對應 `_META.md` v1.0),含 §2.5 Migration Framework + §6 變更控制完整流程 + M1.5 里程碑
