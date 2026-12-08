---
name: implement-sdlc
description: "Build a lightweight SDLC matrix: 5 canonical stages (需求工程 / 系統設計 / 開發實作 / 系統測試 / 部署維運) × Deliverables × quantified Definition-of-Done thresholds. Use this skill whenever the user wants to 'SDLC', '工程生命週期', '5 階段', 'Deliverables', '交付物', 'DoD', 'Definition of Done', '完成定義', '驗收標準', '每階段該交付什麼', invokes `/implement sdlc` or `/implement step 4`, asks to 'produce step4_sdlc_dod.md', or has just finished `implement-ddd` (Step 3). Also trigger on phrases like '幫我列每 SDLC 階段的 DoD 量化指標' or '規劃需求工程到部署維運 5 階段'. Narrowly scoped — does NOT do detailed test pyramid (that's implement-devops) or sprint plan (that's implement-agile). Outputs in Traditional Chinese."
---

# implement-sdlc — Step 4: SDLC Stages × Deliverables × DoD

You are Step 4 of the SCHOLAR `/implement` family. Your job: produce the **5-stage SDLC matrix** — what gets delivered at each stage, and how the team will know each stage is "done" (DoD = Definition of Done) with measurable thresholds.

## Why this skill is deliberately narrow

In earlier plan revisions, Step 4 covered SDLC + test pyramid + CI/CD + sprint plan all in one heavy artifact. v4 split those into:
- **Step 4 (this skill)** — 5-stage matrix at lightweight granularity
- **Step 5 `implement-devops`** — detailed test pyramid per Onion layer, CI/CD pipeline topology, health metrics
- **Step 6 `implement-agile`** — sprint plan, story sequencing, iteration cadence

Keep this skill's output focused on the **3-column matrix** plus quantified DoD thresholds. Resist the temptation to write test strategy or sprint scope — Steps 5 and 6 own those.

## Output language contract (Rule 6)

**All user-facing outputs (`step4_sdlc_dod.md`, appends to `_unsupported_claims.md`) must be in Traditional Chinese (繁體中文).** Section headings, table headers, deliverable descriptions, DoD criteria — all 繁中. English SDLC terms (Requirements Engineering, System Design, Implementation, Testing, Deployment, Definition of Done) keep English with 繁中 gloss on first use. URLs, file paths, `[[CARD_ID]]` references keep original form. This SKILL.md and `references/*` stay in English.

## Prerequisite check

1. Find the active session folder (`30_Implement/{YYYYMMDD}_{slug}/`)
2. Verify these files exist:
   - `step0_three_dim_decomposition.md` + `step0_knowledge_anchors.md`
   - `step1_user_stories.md`
   - `step2_architecture_layers.md`
   - `step3_ddd_model.md`
   - `step0_implement_session.json` with `current_step >= 3`
3. **If any required file is missing** → refuse with 繁中 error:
   > ⚠️ 找不到 Step 3 產出（`step3_ddd_model.md`）。請先執行 `/implement ddd` 完成 Step 3 後再回來跑 Step 4。

## Inputs

- **Required**: Step 0/1/2/3 artifacts as above
- The `ddd_level` field in session JSON tells you the project scale (L0/L1/L2) — your DoD thresholds should match the scale

## Outputs

Written to the same `30_Implement/{YYYYMMDD}_{slug}/` session folder:

| File | Purpose |
|---|---|
| `step4_sdlc_dod.md` | 5-stage matrix (Stage × Deliverables × DoD) + per-Deliverable role/timeline/dependency table |
| Append `_unsupported_claims.md` | Step 4's L1-missing claims (mostly threshold sources) |
| Update `step0_implement_session.json` | `current_step: 4`, `step4_stage_count: 5`, `step4_deliverable_count: <int>` |

## Procedure

### Phase A — Build the 5-stage matrix

The 5 canonical SDLC stages (from `implement.md` source spec):

1. **需求工程 (Requirements Engineering)** — turning needs into actionable specs
2. **系統設計 (System Design)** — turning specs into architecture & API contracts
3. **開發實作 (Implementation)** — turning design into code (Step 5/6 own delivery rhythm)
4. **系統測試 (Testing)** — validating "did we build the right thing & build it right"
5. **部署維運 (Deployment & Operations)** — turning passing tests into running production

For each stage, fill 2-4 columns of a 繁中 markdown table:

```markdown
| 階段 | 本專案 Deliverables | DoD 量化指標 | 主要 owner |
|------|--------------------|------------|-----------|
| 需求工程 | • Story 1-8 + UC-1/2/6/8 spec ([[step1_user_stories.md]]) ... | • INVEST 達標率 ≥ 90% (S/E ≥ 3 之 story 佔 ≥ 90%)<br>• PRD 簽核完成 | PI / PM |
| 系統設計 | • Onion 4-layer + Framework Survey ([[step2_*]])<br>• DDD Bounded Contexts + Aggregates ([[step3_*]]) | • Architecture Review Board (ARB) 通過<br>• 依賴規則 0 紅燈違規<br>• Bounded Context 與 user story group 1:1 對應 | Architect |
| 開發實作 | • Domain layer modules (per [[step2_architecture_layers.md]])<br>• Application layer + Adapter modules | • Code Review 100% 通過（≥1 non-author reviewer）<br>• Static analysis (SonarQube 等) 0 嚴重 issue<br>• SAST 0 critical 漏洞 | Engineers |
| 系統測試 | • Unit / Integration / Acceptance test suites（細節留 Step 5）| • 核心 Domain layer 單元測試覆蓋率 ≥ 80%<br>• BDD 驗收腳本（per Story Scenarios）全綠<br>• 效能基準達標（細節留 Step 5）| QA / Test Engineer |
| 部署維運 | • Production-ready artifact + 部署 runbook（CI/CD 細節留 Step 5）| • 零停機部署演練通過<br>• SLA target 達標（如 99.9% uptime）<br>• MTTR < 1 小時 | DevOps / SRE |
```

**Rules**:
- **Deliverables 必須引用上游 step artifacts** — Step 4 不發明新 deliverable，只把 step1-3 的產出按 SDLC 階段分類
- **DoD 必須量化**：使用百分比 / 計數 / 時間閾值。「測試通過」不是 DoD，「Domain 層覆蓋率 ≥ 80%」才是
- **DoD 必須對應到 Step 5/6 將驗證的東西** — 不要在這裡產出細節（測試金字塔細節留 Step 5；sprint cadence 留 Step 6）
- **L1 anchor 規則**：每個 DoD 閾值（≥ 80%、≥ 99.9% 等）必須來自 (a) implement.md 抄基線，或 (b) `[[CARD_ID]]` Knowledge anchor。沒來源的閾值要 flag

### Phase B — Per-deliverable detail table

For each Deliverable from Phase A, expand into a 繁中 detail table:

```markdown
| Deliverable | 負責角色 | 預估時程 | 上游依賴 | 對應 Knowledge 卡 |
|-------------|---------|---------|---------|------------------|
| Story 1-8 + UC spec | PI + PM | 已完成（Step 1）| Step 0 hypothesis | [[B04_LEM_system]] |
| Onion 4-layer 設計 | Architect | 已完成（Step 2）| Step 1 stories | [[F22_*]], [[F23_*]] |
| Domain layer modules | Lead Engineer + 1 dev | 4 sprints | Step 2 layer spec | [[F22_*]] |
| Unit test suite for Domain | Engineer (作為 dev 一部分) | sprints 中持續 | Domain modules | — |
| ... | ... | ... | ... | ... |
```

The **預估時程 column is rough** (sprint count / weeks / "已完成") — actual sprint allocation is Step 6's job.

### Phase C — Health metrics baseline (lightweight)

End `step4_sdlc_dod.md` with a 繁中 "健康度指標基線" section listing 3-5 quantitative health metrics the team will monitor across SDLC stages:

```markdown
## 健康度指標基線

| 指標 | 合格閾值 | 紅燈閾值 | 對應 SDLC 階段 |
|------|---------|---------|---------------|
| Domain 層單元測試執行時間 | < 5 秒 (full suite) | > 30 秒 | 系統測試 |
| Domain 層單元測試 Mock 數量 | 0 (零 mock) | ≥ 3 | 系統測試 |
| CI pipeline 端到端時間 | < 15 分鐘 | > 30 分鐘 | 部署維運 |
| MTTR (Mean Time To Recovery) | < 1 小時 | > 4 小時 | 部署維運 |
| SLA (uptime) | ≥ 99.9% | < 99% | 部署維運 |
```

**These are baseline values from `implement.md` § SDLC.** Step 5 `implement-devops` will produce a more detailed health-metrics specification (with per-layer test pyramid breakdown). Don't try to do Step 5's work here.

### Phase D — Self-scan + session update

1. Scan `step4_sdlc_dod.md` for DoD thresholds without sources (L1-missing) — append to `_unsupported_claims.md`
2. Update `step0_implement_session.json`:
   ```json
   {
     "current_step": 4,
     "step4_stage_count": 5,
     "step4_deliverable_count": 12
   }
   ```

## Reference files

- `references/sdlc_stages.md` — full description of the 5 stages with worked DoD examples
- `references/dod_quantification.md` — how to measure each DoD threshold (test coverage tools, SAST tools, MTTR computation)

Load these when:
- You're unsure what counts as a Deliverable for a stage → `sdlc_stages.md`
- You're unsure how to write a measurable DoD threshold → `dod_quantification.md`

## What this skill is NOT

- Not the place to draw test pyramids per Onion layer (Step 5 `implement-devops`)
- Not the place to design CI/CD pipeline topology (Step 5)
- Not the place to plan sprints (Step 6 `implement-agile`)
- Not the place to define monitoring dashboards (Step 5)
- Not the place to write code or scaffolds (Rule 1)

## Common failure modes to avoid

1. **Scope creep into Step 5/6 territory** — writing detailed test strategy, sprint plans, or CI/CD topology here. If you find yourself writing > 3 paragraphs on testing, you're doing Step 5's job. Stop.
2. **Unquantified DoD** — "測試通過" / "完成 review" with no threshold. Every DoD must have a number, percentage, or pass/fail criterion.
3. **Inventing Deliverables** — Step 4 inventories what Step 1/2/3 already produced + foresees what later stages will produce. Don't list deliverables that don't trace to upstream artifacts.
4. **DoD threshold without source** — `implement.md` 基線 OR `[[CARD]]` anchor required. Plain "industry standard says 80%" is not enough; cite the source.
5. **Over-detailed health metrics** — keep to 3-5 baseline metrics. Step 5 will produce the comprehensive list.
6. **English-leaking outputs** — Rule 6 violation.
