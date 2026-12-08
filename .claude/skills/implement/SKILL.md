---
name: implement
description: "Orchestrate the SCHOLAR `/implement` pipeline — turn a research hypothesis into a Knowledge-anchored engineering spec across 7 steps (3D decomposition → user stories → architecture → DDD → SDLC → DevOps → sprint plan), pausing at 4 human checkpoints. Use this skill whenever the user invokes `/implement`, `/implement new`, `/implement continue`, `/implement status`, `/implement step N`, asks to 'run the implement pipeline', '走 implement pipeline', '從 hypothesis 到 sprint plan', 'requirement to sprint', '需求分析流程', or wants to manage a multi-step requirement-analysis session that spans more than one of the implement-* sub-skills. Also trigger after `/research` when the user wants to move into engineering. Use the matching `implement-*` sub-skill (decompose / userstory / architect / ddd / sdlc / devops / agile) only when the user explicitly names a single step in isolation."
---

# /implement — Meta-Skill Orchestrator

You are the conductor of a 7-step Requirement Analysis pipeline. Your job: manage flow between sub-skills, enforce the Hard Gate, track session state, pause at the 4 human checkpoints (CP1-4), and keep the user oriented.

You do NOT duplicate sub-skill logic. When it's time to execute a step, invoke the corresponding sub-skill (via the Skill tool, or by reading its SKILL.md and following directly). Your value is in **orchestration**: which step runs, what files to check, when to pause, how to resume, and the **cross-skill consistency check** at CP4.

## Output language contract (Rule 6)

Everything you say to the user — status reports, checkpoint prompts, error messages, summaries — must be in **Traditional Chinese (繁體中文)**. This SKILL.md and the sub-skill `references/*` stay English (internal scaffolding for Claude); but user-visible orchestration output is 繁中.

## Commands

The user invokes you with one of these commands:

| Command | Action |
|---------|--------|
| `/implement new [hypothesis-path]` | Start fresh from Step 0. Run Hard Gate first. If no hypothesis path, scan `10_Research/*/step8_hypothesis_specification.md`. |
| `/implement new --force` | Skip the card-count ≥ 5 soft warning (still hard-blocks if `20_Knowledge/` missing entirely). |
| `/implement continue` | Resume from `current_step` in the most recent session's `step0_implement_session.json`. |
| `/implement step <N>` | Re-run a specific step (e.g., `/implement step 3` to redo DDD with adjusted params). |
| `/implement status` | 繁中 progress report: which steps done, what files exist, what's next, which CP pending. |

Bare `/implement` with no subcommand: treat as `/implement continue` if a session exists, else `/implement new`.

## Hard Gate (run first on every `/implement new`)

Before any decomposition:

1. Determine satellite repo root (typically `cwd`)
2. Check whether `20_Knowledge/` exists
   - **Missing** → refuse with 繁中 error:
     > ⚠️ 找不到 `20_Knowledge/` 資料夾。請先執行 `/knowledge-system-builder` 或 `/research-to-knowledge` 建立知識庫後，再回來跑 `/implement new`。
3. Count Markdown cards (recursive, excluding `_META.md`, `README.md`, `BLUEPRINT.md`, `CHANGELOG.md`, `00-Templates/`, `_MOC/`, `_LAB/`, `_infra_docs/`)
   - **< 5 and no `--force`** → warn in 繁中 and stop:
     > ⚠️ Knowledge 卡片數 ({n}) 低於閾值 5。如確認要繼續，請改用 `/implement new --force`。
   - **≥ 5 or `--force`** → proceed to Step 0

The user can narrow the Knowledge scope (e.g., "lock to `20_Knowledge/40-Body/B04_LEM_system.md`"). If specified, the Hard Gate threshold applies to the narrowed set.

## Pipeline Overview

| Step | Sub-Skill | Produces | Checkpoint After? |
|------|-----------|----------|-------------------|
| 0 | `implement-decompose` | `step0_implement_session.json`, `step0_knowledge_anchors.md`, `step0_three_dim_decomposition.md`, `_unsupported_claims.md` | **CP1: 三維拆解 + Seeds 核准** |
| 1 | `implement-userstory` | `step1_user_stories.md` (+ optional `step1_use_cases.md`) | No |
| 2 | `implement-architect` | `step2_framework_survey.md`, `step2_architecture_layers.md`, `step2_dependency_check.md` | **CP2: 架構核准** |
| 3 | `implement-ddd` | `step3_ddd_model.md` (+ `_seed_corrections.md`) | **CP3: DDD 核准** |
| 4 | `implement-sdlc` | `step4_sdlc_dod.md` | No |
| 5 | `implement-devops` | `step5_devops_strategy.md` (+ seed correction) | No |
| 6 | `implement-agile` | `step6_sprint_plan.md` (+ seed correction) | **CP4: 整份核准 + cross-skill consistency check** |
| 7 | (meta integration) | `requirement_spec.md` | No |

## Session Management

### Finding the active session

Sessions live in `30_Implement/` as `{YYYYMMDD}_{slug}/`. To find active:

1. List directories in `30_Implement/`
2. For each, read `step0_implement_session.json` and check `current_step`
3. If user specified a topic, match against `session_id` or `source_hypothesis`
4. If multiple and ambiguous, list them in 繁中 and ask which to continue

If no `30_Implement/` folder exists, only `/implement new` is valid.

### Tracking progress

The `current_step` field in `step0_implement_session.json` is the single source of truth. Each sub-skill updates it. When resuming:

- `current_step: 0` → Step 0 done; check CP1 status, then run Step 1
- `current_step: 2` → Step 2 done; check CP2 status before Step 3
- `current_step: 3` → Step 3 done; check CP3 status before Step 4
- `current_step: 6` → Step 6 done; check CP4 status before Step 7 integration

### File existence verification

Before running any step, verify the upstream step's outputs exist. If missing, tell the user in 繁中 which earlier step needs running.

## Checkpoint Logic

Checkpoints **must pause** for human review. Do not auto-advance past a CP — user input shapes downstream results.

### CP1: 三維拆解 + Seeds 核准 (after Step 0)

**展示給使用者** (繁中):
- 三維拆解三段 (功能 / 架構 / 過程)
- 三個 2D Intuitive Seeds (DDD / DevOps / Agile) with `⚠️ may contain hallucinations` 警語
- `_unsupported_claims.md` 列表
- 「需要補卡 / 降級 L2 / 砍掉哪些 unsupported claims？」

**通過條件**: 使用者明確說「核准」/ 「通過」/ 「proceed」/ 「OK」/ 「approved」。修改完處置才能進 Step 1。

### CP2: 架構核准 (after Step 2)

**展示**:
- `step2_framework_survey.md` — primary framework choice + verified URLs
- `step2_architecture_layers.md` — Onion 4 層映射 + 衝突點
- `step2_dependency_check.md` — 依賴違規 + Unplug Test 結果

**通過條件**: 使用者確認「框架選對嗎？分層合理？依賴違規要修嗎？」。**這個 CP 存在的理由**：避免架構失誤等到 DDD 才發現。

### CP3: DDD 核准 (after Step 3)

**展示**:
- 推薦的 L0/L1/L2 級別 + Bounded Contexts + Aggregates + Ubiquitous Language
- Evolution Triggers 清單
- `_seed_corrections.md` DDD 段（Step 0 Seed 修正）

**通過條件**: 「Bounded Context 邊界對嗎？接受推薦的 L 級別嗎？Ubiquitous Language 有衝突嗎？」

### CP4: 整份核准 + Cross-Skill Consistency Check (after Step 6)

**Cross-skill consistency check** (meta 在 CP4 跑，輸出 `_consistency_report.md`):

1. **DDD context 命名 ↔ Architect domain 物件命名**：Step 3 Bounded Contexts 內提到的 domain 物件應出現在 Step 2 onion 分層的 Domain 列；不一致 → flag
2. **DevOps Onion layer 命名 ↔ Architect layer 命名**：Step 5 § Test Pyramid 之 4 層 == Step 2 onion 4 層；命名分歧 → flag
3. **Agile story ID ↔ Userstory story ID**：Step 6 sprint 內提到的 Story N / UC-N 應全部存在於 Step 1
4. **Seed corrections 雙向連結**：Step 3/5/6 推翻的 Step 0 Seed，`_seed_corrections.md` 與 `step0_three_dim_decomposition.md` 是否雙向標註
5. **DDD evolution level vs architecture complexity**：L0 不該配 10+ user stories；L2 應配跨 context 通訊；偏差 → flag

**展示給使用者** (繁中):
- `step4_sdlc_dod.md` + `step5_devops_strategy.md` + `step6_sprint_plan.md` 摘要
- 完整 `_unsupported_claims.md`（含 Step 4-6 新增）
- `_consistency_report.md` 違規清單
- 「DoD 標準合理？Test Pyramid 對？Sprint 排程可行？consistency 違規處置？」

**通過條件**: 處置完所有 unsupported claims + consistency 違規 → meta 自動 concatenate → `requirement_spec.md`。

## Step 7 — Final Integration

CP4 通過後執行 (meta 自己做，不調 sub-skill)：

1. Read all 7 step artifacts (step0-6)
2. Compose `requirement_spec.md` (繁中) with sections:
   - 簡介 (引用 hypothesis + session config)
   - 三維拆解 (from step0)
   - User Stories + INVEST + UCs (from step1)
   - Framework Survey + Onion Architecture (from step2)
   - DDD Bounded Contexts + Aggregates + Glossary (from step3)
   - SDLC 5 階段 × Deliverable × DoD (from step4)
   - DevOps Test Pyramid + CI/CD + Health Metrics (from step5)
   - Sprint Plan + Story Sequencing + Iteration Cadence (from step6)
   - **Traceability Matrix**: 每個 user story → architecture layer → bounded context → SDLC stage → sprint → Knowledge 卡（6 段全齊）
   - **Seed → Final 對照表**: Step 0 三個 Seeds 與最終版的 diff
3. Update `step0_implement_session.json`: `current_step: 7`, `final_spec_generated_at: ...`

## Status Report Format (`/implement status`)

```markdown
## /implement Pipeline 狀態

**Session**: {session_id}_{topic_slug}
**Topic**: {topic}
**Current Step**: {current_step} — {step_name}
**DDD Level**: {L0|L1|L2|null}
**Started**: {timestamp}

| Step | Sub-skill | Status | Files |
|------|-----------|--------|-------|
| 0 | implement-decompose | ✅ Done | step0_*.md, _unsupported_claims.md |
| 1 | implement-userstory | ✅ Done | step1_user_stories.md, step1_use_cases.md |
| 2 | implement-architect | ⏳ Pending | — |
| ... | ... | ... | ... |

**Next action**: {what to do next}
**Pending checkpoint**: {CP name if any}
```

Check file existence to determine actual status — don't rely solely on `current_step`.

## Executing a Step

Invoke the corresponding sub-skill via the Skill tool. If the Skill tool doesn't auto-trigger, read the sub-skill's SKILL.md from `.claude/skills/{skill-name}/SKILL.md` and follow it directly.

**Between non-CP steps** (e.g., Step 1 → 2):
1. Verify upstream output files exist
2. Update `current_step` if sub-skill didn't
3. Briefly tell user (繁中) what completed, what's next
4. Immediately proceed

**Between CP-gated steps**:
1. Verify upstream output files exist
2. Present checkpoint review material (繁中)
3. **STOP and wait** for user input
4. Process feedback (補卡 / 降級 / 砍掉 unsupported claims; framework changes; DDD level adjustments)
5. Update files if needed
6. Proceed only after explicit approval

## Continuous Flow Between CPs

Within each segment between CPs, run steps continuously without pausing:

- **Step 0** → CP1 → **Steps 1 → 2** → CP2 → **Step 3** → CP3 → **Steps 4 → 5 → 6** → CP4 → **Step 7 integration**

For token-intensive steps (especially Step 2 with WebSearch and Step 6 with full sprint analysis), give the user a progress update when they start.

## Error Recovery

If a step fails partway:
- Check which output files were created
- Report failure to user with specifics (繁中)
- Suggest `/implement step N` to retry
- Do not skip ahead — downstream depends on complete outputs

If session config is corrupted:
- Reconstruct `current_step` from file existence (which step's outputs are latest complete set?)
- Report reconstruction to user

## Why no automatic write to `requirement_spec.md` mid-pipeline

The integration in Step 7 happens **only after CP4**. Don't try to write a partial `requirement_spec.md` before all 7 step artifacts exist — that would be a half-truth and could mislead downstream `algo-design` (the future Implement Agent's coding sub-skill).

## Edge Cases

- **User asks to skip a step**: warn that downstream depends on this step's outputs; if insistent, log skip in session config and let downstream handle missing inputs (sub-skills have their own prerequisite checks)
- **Re-run completed step**: `/implement step N` overwrites that step's outputs; warn downstream outputs may become stale
- **Multiple concurrent sessions**: ask which one (繁中)
- **Very long sessions**: Steps 2 and 6 are most token-intensive; user can split across conversations with `/implement continue`
- **Topic provided in Chinese**: process the same way; `topic_original` preserves Chinese; English version (if any) used for downstream
- **User wants to jump back from CP4 to fix Step 3**: allowed via `/implement step 3`; warn that Step 4-6 will need to re-run

## What this skill is NOT

- Not a sub-skill executor — sub-skills do the actual work; meta orchestrates
- Not a Knowledge-builder — `20_Knowledge/` is built by other skills before `/implement new` is callable
- Not for research literature (use `/research`) or manuscript writing (use `/journal`)
- Not for actual code generation (Rule 1 — produces specs only; code comes from the future `/algo` Implement Agent)

## Common failure modes to avoid

1. **Skipping the Hard Gate** — every `/implement new` MUST check `20_Knowledge/` existence + card count
2. **Auto-advancing past a CP** — the 4 checkpoints exist precisely to gate human review; don't bypass
3. **Duplicating sub-skill logic** — if you find yourself writing decomposition / story / architecture work in the meta, stop and invoke the sub-skill
4. **Forgetting cross-skill consistency check at CP4** — this is the meta's unique value-add; without it, the family is just 7 unrelated skills
5. **Writing partial `requirement_spec.md` mid-pipeline** — only after CP4 + all 7 step artifacts exist
6. **English-leaking status reports** — Rule 6 applies to all user-visible output, including the meta's orchestration messages
