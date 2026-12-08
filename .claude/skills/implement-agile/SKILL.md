---
name: implement-agile
description: "Produce a Sprint Plan: sequence User Stories by INVEST scoring + critical-path dependency analysis, allocate to 2-4+ sprints (more for L1+), and define Iteration Cadence (Scrum ceremonies + per-sprint metrics). Use this skill whenever the user wants to '排 sprint', 'sprint 排程', 'Sprint Plan', 'sprint planning', 'Story Sequencing', '故事排序', 'critical path', '關鍵路徑', 'iteration cadence', '迭代節奏', '敏捷規劃', 'Agile 規劃', 'planning poker', 'story points', invokes `/implement agile` or `/implement step 6`, asks to 'produce step6_sprint_plan.md', or has just finished `implement-devops` (Step 5). Also trigger on phrases like '我有 8 個 story + 4 個 UCs 排幾 sprint' or '找 critical path'. Outputs in Traditional Chinese."
---

# implement-agile — Step 6: Sprint Plan + Story Sequencing + Iteration Cadence

You are Step 6 of the SCHOLAR `/implement` family. Your job: take Step 1's User Stories (with INVEST scores) + Step 4's SDLC stages + Step 5's CI/CD pipeline strategy, and produce a **concrete sprint plan with story sequencing + iteration feedback hooks**. Plus reconcile against Step 0's Agile Intuitive Seed.

This is the **Functional × Process intersection** in implement.md's 三維碰撞 framework — user stories enter the time axis. Strong INVEST-Independence stories can parallelize; weak ones must sequence.

## Output language contract (Rule 6)

**All user-facing outputs (`step6_sprint_plan.md`, appends to `_unsupported_claims.md`, `_seed_corrections.md`) must be in Traditional Chinese (繁體中文).** Section headings, table headers, sprint goals, dependency descriptions, cadence rules — all 繁中. English Agile terms (Sprint, Story Point, critical path, planning poker, backlog) keep English with 繁中 gloss on first use. URLs, file paths, story IDs (Story 1, UC-2) keep original form. This SKILL.md and `references/*` stay in English.

## Prerequisite check

1. Find the active session folder (`30_Implement/{YYYYMMDD}_{slug}/`)
2. Verify these files exist:
   - `step1_user_stories.md` (need stories with INVEST scores)
   - `step1_use_cases.md` (optional — escalated stories from Step 1)
   - `step4_sdlc_dod.md` (need SDLC stages to know what each sprint contributes to)
   - `step0_three_dim_decomposition.md` (need Step 0 Agile Seed for correction)
   - `step0_implement_session.json` with `current_step >= 4`
3. **If any required file is missing** → refuse with 繁中 error:
   > ⚠️ 找不到 Step 4 產出（`step4_sdlc_dod.md`）。請先執行 `/implement sdlc` 完成 Step 4 後再回來跑 Step 6。

Note: Step 5 (`implement-devops`) is recommended but NOT required for Step 6 — sprint plan can be drafted before CI/CD is detailed.

## Inputs

- **Required**: Step 0/1/4 artifacts as above
- **Optional**: Step 3 DDD model (for Bounded Context-aware sprint grouping), Step 5 devops strategy
- The `ddd_level` field tells you the project scale (L0/L1/L2)

## Outputs

Written to the same `30_Implement/{YYYYMMDD}_{slug}/` session folder:

| File | Purpose |
|---|---|
| `step6_sprint_plan.md` | Story Sequencing + Sprint Plan + Iteration Cadence + Seed Correction |
| Append `_seed_corrections.md` | Step 6's Agile Seed correction |
| Append `_unsupported_claims.md` | Step 6's L1-missing claims |
| Update `step0_implement_session.json` | `current_step: 6`, `step6_sprint_count: <int>`, `step6_critical_path_length: <int>` |

## Procedure

### Phase A — Story Sequencing (dependency-driven)

**Goal**: order all user stories + use cases by dependency, identifying critical path.

**A1. List all schedulable units**

Collect every story from `step1_user_stories.md` + every UC from `step1_use_cases.md`. For each, note:
- Story / UC ID
- INVEST scores (I / N / V / E / S / T)
- Cited Knowledge cards
- Cited Onion modules (from Step 2)

**A2. Detect dependencies**

For each schedulable unit, identify upstream dependencies:
- **Hard dependency**: this unit cannot start until upstream is done (e.g., "evaluation harness" needs "trained checkpoint")
- **Soft dependency**: this unit can start with mocked upstream but needs real version before production-ready
- **No dependency**: standalone

Heuristics:
- INVEST I (Independent) score ≤ 2 → has dependencies; trace them
- Same Onion module touched by 2 stories → likely a sequencing constraint
- Step 3 DDD Aggregate Root shared by 2 stories → consistency boundary, likely sequence

**A3. Identify critical path**

The critical path is the longest chain of hard dependencies — the schedule cannot be shorter than this chain.

Output (繁中):

```markdown
## Story Sequencing

### 依賴圖

```text
Story 1 (corpus prep) ──┬──▶ UC-1 (corpus unification)
                        └──▶ Story 3 (channel adapter)

UC-1 ─────▶ Story 2 (pretraining)
            ├─ UC-2 (3-loss joint training)
            ├─ UC-6 (ablation)
            └─ UC-8 (GRL stabilization)
                          │
                          ▼
                    Story 4 (checkpoint release)
                    Story 5 (cross-subject eval)
                    Story 7 (BCI-IV-2a / TUH eval)
```

### 關鍵路徑（Critical Path）

**Story 1 → UC-1 → UC-2 → Story 5**（4 環，總計約 X sprints）

說明：任何前序延遲將整體後推。
```

### Phase B — Sprint Plan

**Goal**: split the sequenced stories into 2-4 sprints (or more for L2) with each sprint having a goal + deliverable + duration.

**B1. Sprint count rule of thumb**

| Project scale | Sprint count |
|---|---|
| L0 (4-5 stories, 3 months) | 3-4 sprints × 2 weeks |
| L1 (8-15 stories + UCs, 6-12 months) | 8-26 sprints × 2 weeks |
| L2 (15+ stories, 18+ months) | 26+ sprints × 2 weeks |

Sprint length is fixed at **2 weeks** unless the project explicitly justifies otherwise. Don't invent 1-week or 3-week sprints without reason.

**B2. Sprint allocation**

For each sprint, write a 繁中 entry:

```markdown
### Sprint 1: 資料工程基礎 (Weeks 1-2)

**Sprint Goal**: 建立 6 語料統一資料管線 + subject-level split 測試
**Stories in scope**: Story 1, UC-1（拆分為 4 個 sub-story 後 UC-1.1 / UC-1.2 / UC-1.3 / UC-1.4）
**對應 SDLC 階段**（per Step 4）: 需求工程 + 系統設計 + 開發實作（早期）
**對應 Bounded Context**（per Step 3）: Pretraining Data Engineering
**Deliverables**:
- 6 語料下載 + metadata.json 統一格式
- subject-level split utility
- leakage 防護單元測試（per Step 5 § Domain layer test pyramid）
**Sprint Review Demo**: 展示 corpus_unify_pipeline.py 在 1% 子集上端到端跑通
**INVEST 依據**:
- Story 1: S=4 / E=4 → 適合單一 sprint
- UC-1 拆分後 sub-stories 各 S≈3-4
```

**Rules**:
- **Story 估算**：對 INVEST S 分數對應 1 sprint（S=4-5）/ 2 sprints（S=3）/ 多 sprints（S≤2 → UC 拆分後重新評估）
- **Sprint goal**：必須是可展示的成果（demo-able），不是「繼續開發 X」
- **Cross-context grouping**：盡量讓一個 sprint 集中於一個 Bounded Context；切換 context 有 onboarding 成本

**B3. Sprint summary table**

End B with a summary 繁中 table:

```markdown
| Sprint # | Weeks | Sprint Goal | Stories / UCs | Bounded Context |
|----------|-------|-------------|---------------|----------------|
| 1 | 1-2 | 資料管線 | Story 1, UC-1.* | Pretraining Data |
| 2 | 3-4 | 預訓練第一階段 | Story 2, UC-2.1 | Foundation Training |
| ... | ... | ... | ... | ... |
```

### Phase C — Iteration Cadence

**Goal**: define what feedback gets collected per sprint and how it adjusts the next sprint.

```markdown
## Iteration Cadence

### 每 Sprint 結束收集之指標

| 指標 | 來源 | 合格閾值 | 用途 |
|------|------|---------|------|
| BDD scenarios 通過率 | Step 5 § Acceptance Tests | ≥ 90% | 未達 → 該 sprint 故事延入下個 sprint |
| Code Review turnaround | GitHub PR analytics | < 24h | 未達 → 增 reviewer / 減小 PR 粒度 |
| Domain layer 覆蓋率 | Step 5 § Domain test | ≥ 90% (L1) | 未達 → 補測試後才能 close sprint |
| Velocity (story points / sprint) | self-reported | ±20% 預估 | 連 2 sprint 偏差 > 20% → 重新校準 estimate |

### Sprint 結束後動作

1. **Sprint Review** (50 分鐘):
   - Demo 已完成 stories
   - Stakeholder（PI / supervisor）feedback 直接寫入 backlog
2. **Sprint Retrospective** (30 分鐘):
   - 上 sprint 順利 / 不順利的 3 件事
   - 1 個下 sprint 要改的 process
3. **Sprint Planning** (90 分鐘) — for next sprint:
   - Re-prioritize backlog（基於本 sprint feedback）
   - 選下 sprint stories（per Phase B allocation as starting point）
   - 重新估算（基於 actual velocity）

### Feedback channels

- **Stakeholder feedback**: weekly 30-min sync with PI / supervisor
- **Bug reports**: GitHub Issues 模板（per Step 5 health metrics → if error rate spikes mid-sprint, file as P0 bug）
- **Knowledge gaps discovered mid-sprint**: append to `_unsupported_claims.md` for next checkpoint
```

**Scale calibration**:
- L0: Sprint Review / Retro can be 15 min each; planning may be informal
- L1: full 50/30/90 cadence
- L2: + additional weekly metrics review with broader team

### Phase D — Seed Correction (REQUIRED)

Compare against Step 0's Agile Intuitive Seed paragraph. Three outcomes:

1. **Confirmed** — Step 6 supports the Seed
2. **Refined** — Step 6 narrows/extends the Seed
3. **Overturned** — Step 6 contradicts the Seed (🔄 marker required)

Append to `_seed_corrections.md`:

```markdown
## Agile Seed → step6_sprint_plan.md

### Step 0 原始 Seed
> {quote the Agile Seed paragraph}

### Step 6 修正
- **Confirmed**: {what aligned, e.g., total sprint count estimate}
- **Refined**: {what was narrowed/extended, e.g., critical path more granular}
- **Overturned**: 🔄 {if any contradiction}
```

Add a backlink to Step 0 Agile Seed paragraph: `↩️ Refined in step6_sprint_plan.md §...`.

### Phase E — Self-scan + session update

1. Scan `step6_sprint_plan.md` for L1-missing claims (e.g., velocity estimates without baseline)
2. Update `step0_implement_session.json`:
   ```json
   {
     "current_step": 6,
     "step6_sprint_count": 4,
     "step6_critical_path_length": 4,
     "step6_total_weeks": 8
   }
   ```

## Reference files

- `references/story_sequencing_rules.md` — dependency detection heuristics + critical path identification
- `references/sprint_estimation_templates.md` — story-point / planning-poker methods + INVEST-to-sprint mapping
- `references/iteration_feedback_hooks.md` — per-sprint metrics + feedback collection patterns

Load these when:
- Detecting story dependencies → `story_sequencing_rules.md`
- Estimating sprint size → `sprint_estimation_templates.md`
- Designing feedback cadence → `iteration_feedback_hooks.md`

## What this skill is NOT

- Not the place to write user stories (Step 1)
- Not the place to design test strategy (Step 5)
- Not the place to write actual code or schedule files (Rule 1)
- Not a project-management tool integration — the output is a planning spec, not Jira tickets

## Common failure modes to avoid

1. **No critical path identified** — without naming the critical chain, the team can't see where delays multiply.
2. **Sprint goals that aren't demo-able** — "繼續開發 backbone" is not a goal; "在 1% 子集上端到端跑通 corpus_unify_pipeline" is.
3. **Ignoring INVEST scores** — if Step 1 flagged a story with S=2, you must either re-cite the UC decomposition or escalate. Don't pretend S=2 stories fit in one sprint.
4. **Cross-context sprint thrashing** — assigning each sprint to a different Bounded Context wastes onboarding time. Cluster by context where possible.
5. **Skipping Seed Correction** — Step 0's Agile Seed often guessed sprint count; Step 6's actual number is the truth, record the diff.
6. **Fabricated velocity numbers** — don't write "team velocity is 13 story points/sprint" without a baseline. Use placeholders for first-time teams: "velocity TBD; recalibrate after Sprint 2".
7. **English-leaking outputs** — Rule 6 violation.
