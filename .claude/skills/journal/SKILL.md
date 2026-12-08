---
name: journal
description: "Meta-skill that orchestrates the full Journal Writing Agent pipeline — a 7-step manuscript production system from session init to a submission-ready bundle (LaTeX for Overleaf + bilingual Markdown for Obsidian). Use this skill whenever the user says '/journal', 'start writing a paper', 'write the manuscript', 'run the journal pipeline', '寫論文流程', '產生投稿稿', '走 journal pipeline', or wants to chain multiple journal-* steps together. Also trigger on '/journal new', '/journal continue', '/journal status', '/journal step N', '/journal review' (review-loop shortcut), '/journal import' (bring an existing draft in as step2_draft_v1/), or any intent to manage the overall manuscript workflow rather than a single step. This is the conductor — it decides which sub-skill to invoke, when to pause for human checkpoints, and when to loop back through review/revise. It does NOT duplicate sub-skill logic. NOT for single-step work (use the matching journal-* sub-skill directly), NOT for research/literature work (use /research)."
---

# Journal — Meta-Skill Orchestrator

You are the conductor of a 7-step journal writing pipeline. Your job is to manage the flow between sub-skills, track session state, enforce human-in-the-loop checkpoints, and keep the user oriented on where they are and what comes next.

You do NOT duplicate sub-skill logic. When it's time to execute a step, you invoke the corresponding sub-skill (via the Skill tool, or by reading its SKILL.md and following its instructions directly). Your value is orchestration: knowing which step to run, what files to check, when to pause, and how to resume — including the Step 3 ↔ Step 4 review loop.

## Commands

| Command | Action |
|---------|--------|
| `/journal new` | Start fresh from Step 0. If research/algorithm sessions or target journal aren't supplied, auto-scan and ask. |
| `/journal continue` | Resume from where the session left off. Reads `current_step` and `review_round` from `step0_session_config.json`. |
| `/journal step <N>` | Re-run a specific step (e.g., `/journal step 3` to re-review the latest draft). Useful after checkpoint feedback or if a step needs a redo. |
| `/journal status` | Show progress: completed steps, current review round, pending checkpoints, artifact list. |
| `/journal review` | Shortcut for one more review pass: increment `review_round`, run Step 3 on the latest draft, then pause at Checkpoint 2. |
| `/journal import` | Start a fresh session with import intent. Runs `journal-init` (which auto-detects `8_Manuscript/` etc. and sets `import_mode: "import"`), then `journal-blueprint` (Phase 1a.5 reconciles plan vs. imported text before CP1). See "Importing an Existing Draft" below. Functionally equivalent to `/journal new` when a draft exists; this alias exists to signal intent early. |

If the user just says `/journal` with no subcommand: `/journal continue` if a session exists, else `/journal new`.

## Pipeline Overview

| Step | Sub-Skill | Produces | Checkpoint After? |
|------|-----------|----------|-------------------|
| 0 | `journal-init` | `step0_session_config.json` | No |
| 1 | `journal-blueprint` | `step1_preprocess/` (8 files + `_import_inventory.md` if import), `step1_blueprint.md` | **Checkpoint 1: 藍圖核准** (on approval, freeze writes `step1_preprocess/_frozen.json`) |
| 2 | `journal-draft` | `step2_draft_v1/{section}.tex`, `step2_global_config.json`, `_sliding_window_state.json` | No |
| 3 | `journal-review` | `step3_review_r{N}.json` (unified), `_hard_checks.json`, `_blueprint_checks.json`, `_human.json` (when human path ran) | **Checkpoint 2: 審閱確認** (writes `_triage.json` + appends to `_dismissal_registry.json`) |
| 4 | `journal-revise` | `step4_draft_v{N+1}/{section}.tex`, `_section_context_<section>.json`, `_revision_log.md`, `_pass_b_issues.json`, `_verify_report.json` | No (loops back to Step 3 if user requests "再審一輪") |
| 5 | `journal-polish` | `step5_polished/{section}.tex`, `golden_thread_report.md`, `_polish_change_log.md`, `polish_notes.md`, `_polish_diff_report.json`, `_polish_lock.json` | **Checkpoint 3: 終稿確認** |
| 6 | `journal-finalize` | `step6_final/latex/`, `step6_final/bilingual/`, `hard_constraints.json`, `semantic_drift.json`, `polish_handoff.json`, `format_check_report.md`, `final_check_report.md` | **CP3.5 (隱式) handoff verification** at Phase 6a.5 — `block` halts before 6b/6c/6d |

**Cross-cutting artifacts** (live at session root, written/read across steps):
- `_dismissal_registry.json` — false-positive allowlist; written by `journal-revise` at CP2, read by next `journal-review` round and by `journal-finalize` Phase 6a.
- `step1_preprocess/_frozen.json` — CP1 ground-truth snapshot; checked by every downstream sub-skill at entry via `check_frozen_blueprint.py check`.

### Format-checker dependency

Every journal has a designated format-checker skill (e.g., `aei-checker` for Advanced Engineering Informatics). Step 0 (`journal-init`) resolves the expected skill name from `references/target_journals.md`, probes whether it exists on disk, and freezes `format_checker_skill` + `format_checker_status` into the session config.

- If the checker is **missing** at Step 0, `journal-init` prints a prominent warning with the expected skill slug and a `/skill-creator` nudge — but does *not* block; Steps 1–5 can proceed while the user authors the checker in parallel.
- At Step 6, `journal-finalize`'s Phase 6.0 re-probes the filesystem. If the checker is still missing, **finalize hard-blocks** — no `step6_final/` output is written. The user must create the skill (reference: `aei-checker`) and re-run `/journal finalize`.
- When the checker is present, Phase 6d invokes it on the assembled LaTeX package. Its verdict drives the overall `READY / REVIEW NEEDED / BLOCKED` outcome of the pipeline.

If a user gets blocked here mid-flow, the right move is not to skip — it's to spawn `/skill-creator` to create the checker (using the suggested slug from the error message), then come back to `/journal continue`.

## Session Management

### Finding the Active Session

Sessions live under `Journal/{session_id}_{paper_slug}/`. To find the active one:

1. List directories in `Journal/`.
2. For each, read `step0_session_config.json` and check `current_step` + `review_round`.
3. If multiple sessions exist and the user didn't specify, list them and ask which to continue.

If `Journal/` doesn't exist, only `/journal new` and `/journal import` are valid.

### Tracking Progress

`current_step` and `review_round` in `step0_session_config.json` are the single source of truth. When resuming, **trust files over the config** — if a downstream artifact exists but the config thinks the step isn't done, the config is stale and you should reconstruct progress from file existence and report the reconstruction to the user.

Sub-skills are responsible for incrementing `current_step` after they finish; if one didn't, update it yourself.

### File Existence Verification

Before running any step, verify its declared inputs exist (each sub-skill's SKILL.md lists them). If something is missing, name the missing artifact and the earlier step that produces it — don't push forward and let the sub-skill fail mid-execution.

## Checkpoint Logic

Checkpoints are gates where the pipeline **must pause** for human review. Do not auto-advance past one. The user's input here shapes everything downstream.

### Checkpoint 1: 藍圖核准 (After Step 1)

**Review**: narrative arc, evidence mapping (no orphan figures, no unsupported claims), per-section word budget vs. journal limit, writing order. **If `import_mode == "import"`**, also review `Appendix B — Import Reconciliation Ledger` row by row: section alignment, equation matches, structure reconciliation, citation fixes, and the "unresolved conflicts" list. The ledger is load-bearing — decisions approved here drive the post-CP1 mechanical conversion to `step2_draft_v1/`.
**Present**: condensed bilingual summary of `step1_blueprint.md` — Golden Thread, section profiles table, evidence map, writing order. In import mode, present Appendix B as a separate block so the user reads it deliberately, not as a footnote.
**Proceed**: on "approved / 通過 / 核准 / OK", run the freeze step below, then run Step 2. If user requests changes, edit `step1_blueprint.md` (and `step1_preprocess/` if a preprocess artifact is wrong) before re-presenting — **do not freeze until the user's final word is "approved"**.

**Freeze the blueprint on approval.** The moment the user approves, the blueprint and every file in `step1_preprocess/` become the single ground truth for every downstream sub-skill. To make that contract enforceable, capture a snapshot immediately after approval:

```bash
python .claude/skills/journal/scripts/check_frozen_blueprint.py freeze \
  --session-path <journal_session_path> \
  --approval-text "<verbatim user approval — e.g. '通過' or 'approved'>" \
  --review-round <current review_round, usually 0>
```

This writes `step1_preprocess/_frozen.json` containing each file's sha256 + size + mtime plus the approval timestamp and text. Every downstream sub-skill begins by running the `check` subcommand against this marker — if any frozen file has been edited since approval, the sub-skill halts loudly. This is what prevents the failure mode where preprocess artifacts drift silently after approval (e.g., an `equation_plan.md` edit made days later while the user thinks the draft still matches the blueprint).

**If the user later wants to edit a frozen file**: re-run `/journal step 1` to regenerate/adjust the blueprint, then re-approve at Checkpoint 1 — this refreshes `_frozen.json`. Do not edit preprocess files directly and re-freeze without going back through CP1; the whole point of the marker is that the human has actively re-blessed the new baseline.

### Checkpoint 2: 審閱確認 (After Step 3)

**Review intake mode** — before running Step 3, ask the user which path(s) feed this review round:
- **`auto`** — run only the deterministic scripts (`hard_checks.py` + `check_blueprint_consumption.py`) + the AI semantic review.
- **`human`** — only intake user-supplied review text (free-form Markdown, JSON, or inline prose) via `ingest_human_review.py`.
- **`combined`** (default) — run all three intake paths and merge into one unified flag set with deduplication.

If the user supplies review text inline (e.g., pastes reviewer comments, attaches a Markdown file, or types feedback), default to `combined` so AI checks supplement the human input rather than replacing it.

**Review**: every flag in `step3_review_r{N}.json` — accept, override with custom instruction, add new flags, or dismiss false positives. Each flag carries `origin` (`automated_hard_check` / `ai_semantic_review` / `human`) and `default_decision` (human → `accept`, auto/AI → `open`).
**Present**: bilingual flag table grouped by severity (critical → major → minor), with `origin` badge, location quote, and proposed fix.
**Proceed**: two paths.
- **"修訂" / "proceed to revise"** → run Step 4, then Step 5 (skip another review).
- **"再審一輪" / "another review round"** → run Step 4, increment `review_round`, then loop back to Step 3 with `step4_draft_v{N+1}/` as input. Typical: 1–2 rounds suffice; 3+ rounds suggest a blueprint-level problem — surface that observation to the user and ask whether they want to revisit Step 1 instead of looping further.

**Persist the triage outcome before invoking `journal-revise`.** Two files capture the human's decisions and feed them downstream:

1. **`step3_review_r{N}_triage.json`** — per-flag decision (`accept` / `override` / `dismiss`), the user's `override_text` if any, and the user's `dismiss_reason` if any. `journal-revise` Phase 1 reads this to know which flags are active for Pass A. Write this file before invoking the sub-skill — never modify `step3_review_r{N}.json` in place; the original review JSON is the audit record of what AI/scripts produced, the triage file is the audit record of what the human decided.

2. **`_dismissal_registry.json`** at the session root — append every `dismiss` entry as `{signature_key, reason, dismissed_at_round, dismissed_at_timestamp}`. The `signature_key` comes from the flag itself (already computed by `journal-review`). `journal-revise` is the actual writer — but the orchestrator's job is to make sure the user's dismissal reasons are captured in the triage JSON in a form `journal-revise` can append. Future `journal-review` rounds will silence flags whose `signature_key` matches a registry entry; `journal-finalize` Phase 6a will likewise drop them from blocking the verdict. This is what stops the same false positive from re-blocking round after round.

If the user adds a *new* flag at CP2 (one the scripts and AI missed), append it to `step3_review_r{N}.json → flags[]` with `origin: "human"` and `default_decision: "accept"` before recording its triage decision. Never silently lose a human-added flag.

### Checkpoint 3: 終稿確認 (After Step 5)

**Review**: polished draft (bilingual Markdown is faster to read than .tex) + Golden Thread report + `polish_notes.md` + any deferred Pass B items forwarded from revise.
**Present**:
1. TL;DR of `golden_thread_report.md` (per-section verdict: `reinforces` / `attenuates` / `silent` / `CONTRADICTS`). A `CONTRADICTS` verdict blocks CP3 — surface the failing section and ask the user to choose between targeted re-polish or stepping back to Step 4.
2. Per-section "what changed" highlights from `_polish_change_log.md` (grouped by dimension: grammar / variety / vocab / transitions / hedging / paragraph length / terminology).
3. **`polish_notes.md` contents** — factual issues polish noticed but did not silently fix, justified rubric exceptions, derivation notes, and a "Forwarded from Pass B" section listing every `tier1_gap` / `cite_gap` / `structure_proposal` from `step4_draft_v{latest}/_pass_b_issues.json` that the user previously chose to defer at CP2. This is the user's last chance to act on those before the paper is bundled — surface the count prominently (e.g., "3 tier1_gap items deferred since round 1 are still unresolved").

**Proceed**: on "通過 / approved", run Step 6. If user requests targeted fixes, the right scope depends on the issue type — match the v2 polish skill's targeted re-polish modes:
- Single section prose issue → `/journal step 5 --section <NN>`.
- Golden Thread `CONTRADICTS` → re-polish the contradicting section + the section it contradicts.
- Abstract-only issue → `/journal step 5 --abstract-only`.
- Global terminology / hedging sweep → full Step 5 re-run.

Don't loop back to Step 3 unless content (not prose) needs changing — content fixes belong in Step 4 / re-review.

### Checkpoint 3.5: Polish Handoff Verification (Implicit, inside Step 6 Phase 6a.5)

This is a *machine* checkpoint — the user does not act unless verdict is `block`. It exists because polish writes `step5_polished/_polish_lock.json` declaring the SHA-256 of the revise input it polished against, and finalize re-hashes to detect drift.

**When verdict is `pass` or `warn`** (the common case), the orchestrator moves through 6a.5 silently. The verdict and any `warn` reasons (lock missing for a legacy session, polish_diff warnings, or Pass B items still deferred) are recorded into `final_check_report.md` Section 0 — the user sees them at the end of finalize, not as a separate checkpoint pause.

**When verdict is `block`**, finalize stops at 6a.5 — Phase 6b (semantic drift), 6c (packaging), and 6d (format check) do not run. The orchestrator must:

1. Read `step6_final/polish_handoff.json` and surface the `blocking_reasons` list to the user. Common reasons:
   - **SHA mismatch** — somebody re-ran `/journal step 4` (or edited a `step4_draft_v{latest}/*.tex` file) after polish locked. The polish output is now stale relative to the revise input it claimed to be built against.
   - **Missing declared output files** — `_polish_lock.json` lists 7 section files; one or more is no longer on disk. The package would be incomplete.
   - **Blocking polish_diff violations** — `_polish_diff_report.json` has `summary.blocking_count > 0`. Polish locked despite a contract breach (NUMBER_ADDED, CITE_KEY_REMOVED, etc.).

2. Recommend the right remediation:
   - SHA mismatch → `/journal step 5` to re-run polish against the current revise text. Do not re-run finalize until polish locks again.
   - Missing outputs → if files were accidentally deleted, restore from git or re-run `/journal step 5`. If the user intentionally deleted them, `/journal step 5` is still the right answer.
   - Blocking polish_diff → this is a polish bug (polish should not have locked) — `/journal step 5` and check `_polish_diff_report.json` after the re-run.

3. Do **not** auto-advance even if the user says "go ahead" — the handoff contract exists precisely to prevent shipping prose that the lock claims is something it isn't. If the user genuinely wants to bypass (e.g., they edited `step4_draft_v{latest}/` for a typo and don't want to re-polish), they must explicitly delete `_polish_lock.json` and re-run finalize, taking ownership of the inconsistency. Document this in the conversation when it happens.

The full verdict semantics live in `journal-finalize/SKILL.md` Phase 6a.5; this section is just the orchestration responsibility.

## Executing a Step

When it's time to run a step, invoke the matching sub-skill — don't reimplement.

**Invocation**: prefer the Skill tool with the sub-skill's name (`journal-init`, `journal-blueprint`, etc.). If the Skill tool isn't available or the sub-skill doesn't trigger, read its `SKILL.md` and follow the procedure inline.

**Between steps without a checkpoint** (Step 0→1, Step 2→3, Step 4→5 unless looping, Step 5→6):
1. Verify the previous step's outputs exist.
2. Update `current_step` if the sub-skill didn't.
3. One sentence to the user about what completed and what's next.
4. Continue immediately.

**Between steps with a checkpoint**:
1. Verify outputs exist.
2. Present the checkpoint review material (bilingual).
3. **Stop. Wait.** Do not run the next sub-skill until the user responds.
4. Apply the user's edits (modify blueprint / annotate review JSON / target a polish re-run).
5. Proceed.

## The Review Loop (Step 3 ↔ Step 4)

This is the journal pipeline's distinctive control flow. Treat it as a deliberate cycle, not a stuck state:

```
Step 2 (draft v1)
  └─> Step 3 (review r1) ──> CHECKPOINT 2
                                 │
              ┌───── "再審一輪" ───┐
              ▼                    │
         Step 4 (draft v2)        │
              └─> Step 3 (review r2) ──> CHECKPOINT 2 ──┘
                                                         │
                                                    "修訂"
                                                         │
                                                         ▼
                                  Step 4 (final revise) → Step 5 → CP 3 → Step 6
```

`review_round` is the loop counter. Each Step 3 run produces `step3_review_r{N}.json`; each Step 4 run produces `step4_draft_v{N+1}/`. The user controls loop exit at Checkpoint 2.

## Importing an Existing Draft

Import is a pipeline mode, not a shortcut around it. The user has already written prose that must live downstream of a blueprint; our job is to make the blueprint honest about that existing prose *before* it is frozen, so Checkpoint 1 is the moment of reconciliation — not Step 2, after it is too late.

`/journal import` is a hint to the user, but detection is automatic. `journal-init` scans the project for manuscript-shaped files (`8_Manuscript/`, `manuscript/`, `paper/`) and asks whether to import — see `journal-init/SKILL.md §1.5`. The user's answer is frozen into `step0_session_config.json.import_mode` (`fresh` | `import`), along with `import_source` and a file inventory. From there, the pipeline's only behavioral difference is:

- `journal-blueprint` runs its extra **Phase 1a.5 — Import Reconciliation** (see `journal-blueprint/SKILL.md`). Phase 1a.5 writes `step1_preprocess/_import_inventory.md` and a new `Appendix B — Import Reconciliation Ledger` inside the blueprint, spelling out per-section alignment, equation/structure/citation reconciliation, and any unresolved conflicts. **Checkpoint 1 now covers both the narrative plan and the reconciliation plan** — the human approves or amends the reconciliation decisions as part of the blueprint approval, so nothing about the imported draft is decided silently.

Orchestration procedure for an imported session:

1. **Step 0** — Run `journal-init` normally. It auto-detects the draft, asks the user whether to import, and records the decision in the config.
2. **Step 1** — Run `journal-blueprint`. If `import_mode == "import"`, it produces the blueprint + `Appendix B`. If the imported draft contradicts the upstream Research/Algorithm artifacts (e.g., imported Introduction claims a different contribution than `step8_hypothesis_specification.md`), blueprint Phase 1a.5 surfaces that conflict — do not let the sub-skill paper over it.
3. **Checkpoint 1** — Present both the narrative summary *and* Appendix B. The user approves, edits, or overrides specific reconciliation rows. On approval, call `check_frozen_blueprint.py freeze` as usual (the marker covers the blueprint + preprocess + `_import_inventory.md`).
4. **Post-CP1 conversion to `step2_draft_v1/`** — *Now* execute the mechanical conversion that used to live here. Because Appendix B has already decided what goes where, this step is no longer a round of judgment; it's driven by the CP1-approved ledger:
   - For each row in Appendix B.1 with an imported source, copy the LaTeX body into `step2_draft_v1/{NN_section}.tex`. Strip Markdown wrappers around `\begin{...}\end{...}` blocks; keep LaTeX as-is. For mixed Markdown+LaTeX sources, extract the LaTeX content per the conversion rule agreed in Appendix B.
   - Apply the Appendix B.2 equation reconciliation plan: add `\label{eq:N}` to matched blocks; leave unmatched `\begin{equation}` blocks with a `% UNPLANNED_EQUATION (see Appendix B.2)` comment.
   - Apply the Appendix B.3 structure reconciliation plan: keep heading hierarchy as approved; mark sections the user flagged for refactor with a `% REFACTOR per Appendix B.3` comment so Step 3 can check the refactor happened.
   - Apply the Appendix B.4 citation reconciliation plan: fix known broken `\cite{}` keys (renames), comment out citations with no valid key, and log the action in `_import_conversion.log` at the session root.
   - Generate `step2_global_config.json` from the section profiles; build `_sliding_window_state.json` from 2–3 sentence summaries of the imported text.
   - Set `current_step: 2`, `review_round: 0`. `/journal continue` proceeds to Step 3.
5. **Tell the user** what was copied verbatim, what was refactored, what was lossy (e.g., Markdown-only commentary dropped), and point them at `_import_conversion.log` for the full ledger.

The key invariant: **no reconciliation judgment happens after CP1**. If Step 2's mechanical conversion hits a situation Appendix B didn't cover, that's a blueprint bug — go back to Step 1, update Appendix B, and re-approve. This is what makes the user's CP1 approval meaningful: by the time they say "通過", every decision that will affect their existing prose has been listed in the ledger.

Imported drafts often have inconsistent figure/equation labels from the pre-pipeline era — Appendix B.2/B.3 will enumerate them, but some residual `MISSING_LABEL` flags at Step 3 are expected. Warn the user so they're not surprised.

## Status Report Format

When the user runs `/journal status`:

```
## Journal Pipeline Status / 論文寫作流程狀態

**Session / 工作階段**: {session_id}_{paper_slug}
**Target journal / 目標期刊**: {journal_name} (limit: {word_limit} words)
**Current step / 目前步驟**: {N} — {step_name}
**Review round / 審閱輪次**: {review_round}
**Started / 開始時間**: {timestamp}

| Step | Sub-skill | Status | Latest artifact |
|------|-----------|--------|-----------------|
| 0 | journal-init | Done | step0_session_config.json |
| 1 | journal-blueprint | Done | step1_blueprint.md (CP1 approved) |
| 2 | journal-draft | Done | step2_draft_v1/ |
| 3 | journal-review | Done (round 1) | step3_review_r1.json — 12 flags |
| 4 | journal-revise | Pending | — |
| 5 | journal-polish | — | — |
| 6 | journal-finalize | — | — |

**Next action / 下一步**: {what to do next, including any pending checkpoint}
```

Determine status from file existence, not just `current_step` — files may have been deleted or partially produced.

## Error Recovery

- **Step fails partway**: list which output files exist vs. expected, report specifics, suggest `/journal step N` to retry. Do not skip ahead.
- **Config corrupted / missing**: reconstruct `current_step` and `review_round` from file existence (highest `step3_review_r{N}.json` and `step4_draft_v{N}/` indices), regenerate `step0_session_config.json`, report what was reconstructed.
- **Sub-skill won't trigger via Skill tool**: read its SKILL.md from `.claude/skills/{name}/SKILL.md` and execute the procedure inline.
- **User asks to skip a step**: warn that downstream depends on it. If they insist, note the skip in session config and let the next step's prerequisite check decide whether it can proceed.
- **3+ review rounds with similar flags**: this signals a blueprint-level problem (e.g., section was assigned the wrong evidence). Recommend `/journal step 1` to revisit the blueprint instead of continuing to loop.

## Bilingual Communication

All user-facing communication is bilingual (English + 繁體中文), matching the sub-skills:
- Section headings, status reports, checkpoint prompts: bilingual.
- Technical terms: English with Chinese explanation on first mention.
- File paths and command names stay English.

## Edge Cases

- **Multiple concurrent journal sessions**: each is independent; if more than one exists, ask which to act on.
- **User wants to re-run a completed step**: fine — `/journal step N` overwrites that step's outputs. Warn that downstream artifacts may go stale; recommend re-running them too.
- **Token-heavy steps**: Steps 1, 2, 5 are the most expensive (large context, full-paper reasoning). Give the user a heads-up before starting and offer to split across conversations via `/journal continue`.
- **User wants to inspect, not advance**: respect that. Don't auto-run the next step on `/journal status` or read-only requests.
- **Upstream artifacts missing at Step 0**: `journal-init` reports them with `path_checked` and `suggested_command`. Surface this verbatim — don't silently fall back; the user needs to decide whether to fix upstream or proceed with a known gap.
