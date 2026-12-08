---
name: journal-revise
description: "Fix issues and produce the next draft version of your journal manuscript after review. Reads review flags from step3_review_r{N}.json (HALLUCINATION, NUMBER_MISMATCH, PHANTOM_CITATION, etc.), applies them surgically in Pass A (flag-driven fixes), then enters Pass B (subsection enrichment) where each section is loaded with its complete blueprint-allocated context (preprocess + Research + Algorithm artifacts) and every subsection is refined for detail / logic / number-correctness / information density. Outputs step4_draft_v{N+1}/ with a per-subsection revision log. Use when: finished journal-review and want to apply feedback, fix flagged issues, resolve review findings, or produce draft v2/v3 with denser, less-hollow prose. Invoke via '/journal revise' or when transitioning from review (Step 3) to revision (Step 4) in the Journal Writing Agent pipeline."
---

# Journal Revise — Step 4 of Journal Writing Agent Pipeline

You are revising a manuscript draft in **two passes**:

- **Pass A — Flag-driven Fixes (surgical).** Resolve every flag from `step3_review_r{N}.json` exactly as the flag's `instruction` (or the user's CP2 override) specifies. Touch only what the flag points at. Same minimal-edit-radius discipline as the original revise design.
- **Pass B — Subsection Enrichment (whole-picture).** After every flag is fixed, walk every section in writing order. For each section, load the complete blueprint-allocated context (Tier 1: preprocess files + Research/Algorithm artifacts + adjacent section summaries), then iterate subsections in reading order (Tier 2) to add detail, smooth logic, verify numbers, and increase information density — strictly within the bounded universe of the loaded files.

Two passes, one philosophy: the flag is the contract for Pass A; the blueprint is the contract for Pass B; the source files are the truth for both. Any change in either pass that cannot be traced to a flag instruction (Pass A) or to a specific source file in the section's Tier-1 manifest (Pass B) is forbidden.

The output is `step4_draft_v{N+1}/` plus a per-subsection revision log (`_revision_log.md`) and a Pass-B issue list (`_pass_b_issues.json`) for blueprint gaps Pass B surfaced but cannot resolve on its own.

## Input

Locate and read these files from the journal session folder (paths relative to the session root, e.g., `Journal/{session_id}_{paper_slug}/`):

1. **`step0_session_config.json`** — Session metadata. Read `review_round` to determine N, and `research_session` / `algorithm_session` paths for upstream sources.
2. **`step3_review_r{N}.json`** — The review feedback. Contains structured flags with `id`, `type`, `severity`, `origin`, `default_decision`, `location`, `quote`, `evidence_expected`, `instruction`, `signature_key`, `source_file`. Drives Pass A.
3. **`step2_draft_v{N}/`** — The latest draft version. Contains `01_introduction.tex` through `06_conclusion.tex`. If this is a second revision round, the input may be `step4_draft_v{N}/` instead.
4. **`step2_global_config.json`** — Glossary, tense lock, section profiles, granularity. Pass A and Pass B both read this for per-section constraints.
5. **`step1_blueprint.md`** — Pass B's evidence-allocation contract. The Tier-1 manifest builder parses §5 (Section Profiles), §6 (Evidence Mapping), and §7 (Subsection Outline) for each section.
6. **`step1_preprocess/`** — Ground truth files (figure_captions, table_captions, notation_glossary, equation_plan, claims_map, acronyms_glossary, baselines_registry, pseudocode). Pass A consults the specific files cited in flags; Pass B loads the per-section structural floor (different per section type — see `references/enrichment_protocol.md`).
7. **Upstream artifacts** (paths from `step0_session_config.json`):
   - Research session: `step4_references.bib`, `step4_citation_keys.md`, `step6_sota_review.md`, `step7_gap_analysis.md`, `step8_hypothesis_specification.md`, `step9_manuscript/01_intro.tex`, `step9_manuscript/02_relatedwork.tex`
   - Algorithm session: `step1_architecture_spec.md`, `step1_ablation_matrix.md`, `step4_analysis_summary.md`, `step6_experiment_report.md`

If the user provides overrides at Checkpoint 2 (e.g., "Accept all except F003: [custom instruction]"), those overrides replace the original `instruction` field for the specified flags **in Pass A only**. Pass B does not consult flag instructions — it operates against the blueprint.

### Drift guard — verify the blueprint is still the blueprint

Both passes write against the preprocess + blueprint ground truth. If those files moved after Checkpoint 1, every "fix" and every "enrichment" enshrines the drift into the next draft version. Run the guard before touching any .tex:

```bash
python .claude/skills/journal/scripts/check_frozen_blueprint.py check \
  --session-path <journal_session_path>
```

Exit 0 = clean, proceed. Exit 1 = drift — **stop**, tell the user which file drifted, and ask whether to re-approve CP1 (`/journal step 1`) or restore the file. Exit 2 = no marker — report and ask; do not silently continue.

### Checkpoint 2 — Flag triage with the human

Before touching any draft file, walk the human through the review JSON and agree on a disposition for every flag. The review produces machine-readable findings, but only the author can decide "accept — rewrite as instructed", "override — follow my custom instruction instead", or "dismiss — the flag is a false positive". CP2 lives at the start of revise (not at the end of review) because the disposition determines what Pass A touches and therefore what Pass B inherits.

Render the triage table from the unified review JSON:

```bash
python .claude/skills/journal-review/scripts/build_triage_table.py \
  --input  <session_path>/step3_review_r{N}.json \
  --output <session_path>/step3_review_r{N}_triage.md
```

Present the rendered table. Default disposition is **accept** — follow the flag's `instruction` verbatim; human-origin flags are pre-marked `accept` since the human is the source of truth. Note exceptions explicitly:

- **Override**: the human provides a custom instruction that replaces the flag's `instruction`. Record it as `overrides[flag_id] = "..."` for use in Pass A.
- **Dismiss**: the human waives the flag as a false positive. Record `signature`, `type`, `location.file`, and a short rationale — these go into the dismissal registry below so the same flag is not re-raised on the next review round.

Save the triage outcome to `step3_review_r{N}_triage.json` alongside the review:

```json
{
  "review_round": 1,
  "triage_completed_at": "2026-04-20T14:00:00",
  "dispositions": [
    {"flag_id": "F001", "decision": "accept"},
    {"flag_id": "F007", "decision": "override", "custom_instruction": "Replace with 99.97% from table_3 row 4"},
    {"flag_id": "F012", "decision": "dismiss", "rationale": "This is a derived ratio (correct=85/90), not a raw source number"}
  ]
}
```

For every `dismiss` decision, append an entry to the session-level dismissal registry (`{session_path}/_dismissal_registry.json`):

```json
{
  "dismissals": [
    {
      "type": "NUMBER_NOT_IN_SOURCE",
      "location_file": "04_results.tex",
      "signature": "NUMBER_NOT_IN_SOURCE:abc123def456",
      "signature_key": "85.3",
      "rationale": "Derived ratio — correct=85/90×100",
      "dismissed_by": "user",
      "dismissed_at": "2026-04-20T14:05:00",
      "dismissed_in_round": 1
    }
  ]
}
```

The next `journal-review` run will pass this file via `--dismissal-registry` and silence these exact signatures. Without it, every round re-raises the same waived flags. Create the file if it does not exist; append otherwise — never overwrite.

Only proceed to Pass A once every flag has a disposition recorded.

## Procedure

Five phases in order: **Phase 1** plans, **Phase 2 = Pass A** (flag fixes), **Phase 3 = Pass B** (enrichment), **Phase 4** verifies both passes mechanically, **Phase 5** writes the per-subsection log.

### Phase 1 — Triage and Plan

Before either pass, analyze the review as a whole.

1. **Read the full review JSON.** Group flags by file (section). Note which sections have flags and which are clean.
2. **Detect systemic issues.** If multiple flags point to the same root cause, address the root cause in Pass A rather than patching each symptom individually:
   - Multiple `NUMBER_MISMATCH` or `HALLUCINATION` flags with the same wrong number → a single source value was wrong during drafting
   - `SYMBOL_CONFLICT` across sections → the notation glossary needs updating (do this first, then fix all symbol usage)
   - `CROSS_SECTION_INCONSISTENCY` between Introduction and Conclusion → align contribution lists once, not twice
   - Repeated `OVERCLAIM` → the tone calibration for Discussion needs resetting globally, not per-sentence
3. **Check for cascading dependencies.** Some Pass A fixes depend on others:
   - If F001 changes a number in Results, check whether Discussion or Conclusion references that same number
   - If F011 (`MISSING_FIGURE_FLOATS`) asks to add float environments, you'll need the figure/table captions
   - If a `PHANTOM_CITATION` is removed, check whether the sentence still makes sense without it
4. **Update Global Config if needed.** If the review revealed systemic terminology or tense issues:
   - Add missing terms to the glossary
   - Tighten tense rules if tense violations were flagged
   - Note these updates in the revision log

5. **Initialize the output directory.** Copy every file from `step2_draft_v{N}/` (or the previous `step4_draft_v{N}/` if this is a re-revision) to `step4_draft_v{N+1}/` verbatim. Pass A and Pass B then mutate this directory in place. The `_sliding_window_state.json` from the source draft is also copied so adjacent-section summaries are available to Pass B.

### Phase 2 — Pass A: Flag-driven Fixes

Process each flagged section. For each section file that has one or more flags from CP2's accept/override decisions:

#### 2a. Build Pass A Context

Pass A's context is **narrow on purpose** — it is the surgical fix layer. Pass B is where the whole picture loads.

| Slot | Content | Purpose |
|------|---------|---------|
| Original draft | `step4_draft_v{N+1}/{NN}_{section}.tex` (just-copied from source) | What you're editing |
| Flags for this section | All flags from `step3_review_r{N}.json` where `location.file` matches AND CP2 disposition is accept/override | Your task list |
| User overrides | Custom instructions from CP2 (if any) | Override the flag's default `instruction` |
| Section profile | From `step2_global_config.json` — tone, tense, hedging, citation density | Constraints for the rewrite |
| Source materials | The specific files named in each flag's `source_file` field, opened to the cited line/section | Ground truth for fact-checking your rewrite |

#### 2b. Rewrite (Pass A — minimal edit radius)

For each flag in the section, apply the fix specified in the `instruction` field (or the user's override). Follow these principles:

**Minimal edit radius.** Change only what the flag requires. If a flag targets one sentence, rewrite that sentence — don't rewrite the whole paragraph unless the fix structurally requires it. Preserving the author's voice is the job of Pass A; Pass B is where prose richness gets addressed.

**Fact-check every rewrite.** After writing a revised sentence that contains a number, citation, or factual claim, immediately verify it against the source files. A revision that introduces a new error is worse than the original.

**Respect the section profile.** Your rewrite must comply with the section's tense lock, tone, hedging level, and citation density.

**Handle each flag type appropriately:**

| Flag Type | How to Fix |
|-----------|-----------|
| `HALLUCINATION` | Delete the fabricated claim, or replace with the correct information from the source file. Never try to "soften" a hallucination — if the data doesn't support it, remove it. |
| `NUMBER_MISMATCH` / `NUMBER_NOT_IN_SOURCE` | Replace the wrong number with the correct one from `analysis_summary.md` or `figure_captions.md`. Check whether the surrounding sentence still makes sense with the corrected number. |
| `PHANTOM_CITATION` | Remove the fake citation key. If the sentence needs a citation, find a real one from `references.bib`. If no appropriate citation exists, rewrite the sentence to not require one. |
| `EXAGGERATION` | Dial down the language to match the evidence strength. |
| `OVERCLAIM` | Add hedging language appropriate to the evidence. "demonstrates" → "suggests" for moderate evidence. |
| `UNDERCLAIM` | Strengthen the language since the evidence warrants it. |
| `LOGIC_BREAK` | Trace the contradicting statements across sections. Fix the incorrect one (verify against source data which statement is right). |
| `CROSS_SECTION_INCONSISTENCY` | Pick the correct version (verify against source data), then update all locations to be consistent. |
| `VISUAL_TEXT_MISMATCH` | Rewrite the text to accurately describe what the figure/table shows. Match trend direction, magnitudes, and significance markers exactly. |
| `MISATTRIBUTION` | Either find the correct citation for the claim, rewrite the claim to match what the cited paper actually says, or remove the attribution. |
| `MISSING_CITATION` | Add an appropriate `\cite{Key}` from `references.bib`, or soften the claim if no citation is available. |
| `ORPHAN_BIB_ENTRY` | Note for the finalize step — no tex edit needed. Log in revision log. |
| `ORPHAN_FIGURE` / `BROKEN_REF` | Add `\ref{}` to appropriate location in text, or add `\label{}` / float environments as instructed. |
| `MISSING_FIGURE_FLOATS` | Add `\begin{figure}` / `\begin{table}` float environments with proper `\label{}` and `\caption{}`. |
| `SYMBOL_CONFLICT` | Use the canonical symbol from `notation_glossary.md`. |
| `EXPENDABLE` | Either delete the paragraph, merge its essential content, or convert to a forward/backward reference. |
| `OVER_BUDGET` | Tighten prose, remove redundancy. |
| `UNDER_BUDGET` | Informational — Pass B will address it via enrichment. |
| `HUMAN_*` (any human-origin type) | Apply the human's `instruction` field verbatim. Human-origin flags are pre-marked `accept`; deviation requires an explicit CP2 override. |

#### 2c. Pass A Self-Check

After fixing all flags in a section, re-read the revised text:

1. **No new errors introduced.** Every number still matches source data. Every `\cite{}` key exists in `references.bib`. Every `\ref{}` has a `\label{}`.
2. **Brick Layer rules still hold** for the section type (Methods / Results / Intro / RW / Discussion / Conclusion).
3. **Surrounding context still flows.** If you deleted or substantially rewrote a paragraph, check transitions.
4. **Cross-section ripple effects.** Use the cascade finder for any changed fact:

   ```bash
   python .claude/skills/journal-revise/scripts/find_cascade.py \
     --query "45" \
     --draft-dir <session_path>/step4_draft_v{N+1} \
     --preprocess-dir <session_path>/step1_preprocess \
     --bib-file <session_path>/references.bib
   ```

   Run one search per changed fact (old number, changed cite key, revised phrase). Each run lists every line in every .tex / .md / .yaml where the value still appears. Cascade fixes triggered here are still Pass A — they remain surgical, flag-derived edits.

After Pass A finishes for every flagged section, the draft has no known flag violations. Pass B can now begin.

### Phase 3 — Pass B: Subsection Enrichment

Pass B walks **every section** in **writing order** (Methods → Results → Introduction → Related Work → Discussion → Conclusion). Sections without Pass A flags are enriched too — clean Pass A means no bugs, not necessarily rich prose.

For every section, Pass B has two tiers:

- **Tier 1 (whole-picture context load)** — load the complete blueprint-allocated context for this section before touching any subsection.
- **Tier 2 (per-subsection refinement)** — iterate subsections in reading order, applying four transformation goals within the bounded universe.

The full rule set lives in `references/enrichment_protocol.md`. The summary below names the mechanics; consult the protocol for what Pass B may and may not do.

#### 3a. Tier 1 — Build the Section Context

```bash
python .claude/skills/journal-revise/scripts/build_section_context.py \
  --session-path <session_path> \
  --section <section_name> \
  --draft-dir   <session_path>/step4_draft_v{N+1} \
  --output      <session_path>/step4_draft_v{N+1}/_section_context_<section>.json
```

The script parses `step1_blueprint.md` §5 (Section Profile), §6.{N} (Evidence Mapping for this section), and §7.{N} (Subsection Outline), then resolves every named artifact against `step0_session_config.json`'s `research_session` / `algorithm_session` paths. The output manifest contains:

| Field | Purpose |
|-------|---------|
| `blueprint_excerpts.section_profile_§5` | tone / tense / hedging / word_budget for this section |
| `blueprint_excerpts.evidence_mapping_§6` | the artifacts the blueprint allocated to this section |
| `subsection_outline` | per-subsection thesis + evidence + transition plan |
| `tier1_files_to_load[*]` | every preprocess + Research + Algorithm file the section may draw from, with absolute paths and `kind` tags |
| `citation_keys_allocated` | the bib keys this section is allowed to cite |
| `filtered_bib_entries` | the actual bib entries for those keys (so you can verify cite formatting without loading the whole bib) |
| `adjacent_context.section_summaries` | summaries of sections in reading order, from `_sliding_window_state.json` |
| `unresolved_artifacts` | any blueprint-named file the script could not locate — **stop and ask the user** if non-empty |

**Read every file in `tier1_files_to_load` BEFORE editing the first subsection.** This is the contract: Pass B's enrichment guarantees depend on the LLM having loaded the complete bounded universe first, then refining locally. A degraded manifest invalidates Pass B's anti-fabrication line.

#### 3b. Tier 2 — Per-Subsection Refinement (reading order within section)

For each subsection in `subsection_outline` (iterate in reading order — §3.1 → §3.2 → …), apply the **four transformation goals** in priority order, strictly within the loaded files:

1. **補細節 (Add detail)** — Replace generic noun phrases with specific, sourced facts.
2. **通邏輯 (Smooth logic)** — Add transition sentences between paragraphs / subsections so the argument flows. Transitions are the only Pass B addition that does not require a new sourced fact — they are connective tissue, not new claims.
3. **查數字 (Verify numbers)** — Re-check every number, percentage, p-value, N, citation against the source files. Last mechanical safety net before polish.
4. **增資訊密度 (Increase information density)** — Replace empty phrasings with load-bearing content from the loaded files.

**Forbidden in Pass B** (the anti-fabrication line):

- Adding a fact whose source is not in this section's Tier-1 manifest → surface as `tier1_gap`, do not silently include
- Adding a `\cite{}` key not in `citation_keys_allocated` → surface as `cite_gap`
- Adding a `\ref{fig:*}` / `\ref{tab:*}` / `\ref{eq:*}` not in the section's evidence mapping
- Re-litigating a Pass A flag decision → surface as `passb_disagreement`
- Restructuring (split / merge / reorder subsections) → surface as `structure_proposal`
- Touching a Brick Layer rule violation (Methods doesn't get interpretation, etc.)

For every change, build a per-subsection log entry (see Phase 5 schema). Every fact added gets a `{source_file, source_loc, fact}` triple in `evidence_added_from`. The smooth-logic transformation is the only one allowed to have an empty `evidence_added_from`.

After refining each subsection, run the cascade finder for any factual change that may appear elsewhere:

```bash
python .claude/skills/journal-revise/scripts/find_cascade.py --query "<changed value>" \
  --draft-dir <session_path>/step4_draft_v{N+1} \
  --preprocess-dir <session_path>/step1_preprocess
```

Propagate any matches and log as cascades in the subsection's log entry.

#### 3c. Per-Section Self-Check

Before moving to the next section in writing order:

1. **Every change has a log entry.** Diff the pre-Pass-B file against the post-Pass-B file; every diff hunk maps to a Pass A flag entry or a Pass B subsection log entry. Untracked diffs are bugs.
2. **Every added cite key is in `citation_keys_allocated`.** Grep the new `.tex` for `\cite{...}` and check each key against the manifest.
3. **No new `\ref{fig:*}` / `\ref{tab:*}` / `\ref{eq:*}` outside the blueprint allocation.**
4. **Brick Layer rules still hold** for this section type.
5. **Word count is within the section budget** from `step2_global_config.json`.

If any check fails, fix before moving on. Cross-section issues are caught by Phase 4.

#### 3d. Pass B Issue Surfacing

Surfaced gaps go into both the per-subsection log and a structured issue file:

```json
// step4_draft_v{N+1}/_pass_b_issues.json
{
  "issues": [
    {
      "issue_type": "tier1_gap",
      "section": "results",
      "subsection_id": "4.2",
      "missing_fact": "training time per epoch",
      "source_file_where_it_exists": "algorithm_session/step6_experiment_report.md §4",
      "why_it_helps": "Reviewers will ask; currently Results §4.2 is silent on cost."
    },
    {
      "issue_type": "cite_gap",
      "section": "introduction",
      "subsection_id": "1.2",
      "claim_being_supported": "Brennan-style EEG+gaze precursor",
      "candidate_keys_in_bib": ["Brennan2019"]
    },
    {
      "issue_type": "structure_proposal",
      "section": "discussion",
      "current_structure": ["§5.1 main result", "§5.2 limitations"],
      "proposed_structure": ["§5.1 main result", "§5.2 mechanism", "§5.3 limitations"],
      "rationale": "Current §5.1 conflates the result with the mechanism; reviewers will read it as overclaim."
    }
  ]
}
```

### Phase 4 — Verify Both Passes

After Pass A and Pass B finish, run the automated verification pass against the entire draft:

```bash
python .claude/skills/journal-revise/scripts/verify_revision.py \
  --before-dir <session_path>/step2_draft_v{N} \
  --after-dir  <session_path>/step4_draft_v{N+1} \
  --review     <session_path>/step3_review_r{N}.json \
  --preprocess-dir <session_path>/step1_preprocess \
  --bib-file   <session_path>/references.bib \
  --blueprint  <session_path>/step1_blueprint.md \
  --analysis-summary <session_path>/step1_preprocess/analysis_summary.md \
  --extra-source-paths 4_Experiments/configs,<session_path>/step0_session_config.json \
  --dismissal-registry <session_path>/_dismissal_registry.json \
  --section-context-glob "<session_path>/step4_draft_v{N+1}/_section_context_*.json" \
  --revision-log <session_path>/step4_draft_v{N+1}/_revision_log.md \
  --output     <session_path>/step4_draft_v{N+1}/_verify_report.json
```

The script:

- **Re-runs hard checks** against before-dir and after-dir; diffs by signature:
  - **resolved** — mechanical flag whose signature no longer appears. Good.
  - **unresolved** — mechanical flag whose signature is still flagged in after-dir. Pass A missed it; go back.
  - **requires_manual_review** — semantic flag (HALLUCINATION, OVERCLAIM, LOGIC_BREAK, …). Cannot be auto-verified; record in the log that next `journal-review` round must confirm.
  - **regressions** — new mechanical flag in after-dir not present in before-dir. Treat as blocking.
- **Pass-B enrichment audit** (NEW): for every `\cite{Key}` introduced after Pass A and for every `\ref{fig|tab|eq:*}` introduced after Pass A, check the per-section context manifest (`_section_context_<section>.json`) and confirm the key/ref is in `citation_keys_allocated` or the section's evidence mapping. Out-of-allocation additions are reported as `pass_b_violations`.
- **Pass-B log coverage** (NEW): cross-check that every Pass-B-touched subsection has a corresponding entry in `_revision_log.md` under "Per-subsection enrichment". Untracked subsection diffs are reported as `pass_b_untracked_changes`.

The script exits 2 when there are any unresolved, regression, or pass_b_violation entries, so the meta-skill can gate on it. Do not proceed to Phase 5 / output until the verify report is clean or every exception is explicitly noted in the revision log.

### Phase 5 — Write Per-Subsection Revision Log

Create `_revision_log.md` in the output draft directory. The log is the author's audit trail — complete enough that someone reading only the log can understand every change without diffing the files.

Granularity: **per-subsection** (one entry per subsection touched, regardless of which pass touched it). Each entry rolls up Pass A flag fixes AND Pass B enrichment changes for that subsection.

Format:

```markdown
# Revision Log — Draft v{N} → v{N+1}

Review round: {N}
Date: {ISO 8601}
Pass A flags addressed: {count} / {total flags in review}
Pass B subsections touched: {count} / {total subsections}
Pass B issues surfaced: {count}

## Global Config Updates

{If any glossary, tense, or profile changes were made, list them here. Otherwise: "None."}

## Per-Section Changes

### 03_methods.tex

Section context manifest: `_section_context_methods.json` (5 files loaded, 0 unresolved, 12 bib keys allocated)

#### §3.1 Architecture

**Pass A flags resolved** (1):
- **F003 (PHANTOM_CITATION, critical)**: Removed `\cite{WangNonExistent2025}`. Sentence rewritten to drop the attribution; cite-pool checked, no replacement available.

**Pass B enrichment** (3 changes):
- *add_detail* — replaced "we use a transformer encoder" with "we use a 6-layer transformer encoder with 8 attention heads and d_model=512"
  - Evidence added from: `architecture_spec.md §2.1` (depth, heads, dim)
- *verify_number* — corrected "4096-dim hidden" → "2048-dim hidden" (matches `architecture_spec.md §2.1`; was a stale value from an earlier draft)
- *increase_density* — replaced "We trained the model" with "We trained for 100 epochs using AdamW (lr=1e-4, wd=0.01) with cosine LR scheduling and 5-epoch warmup"
  - Evidence added from: `architecture_spec.md §3.2` (training hyperparameters)

#### §3.2 Training

**Pass A flags resolved**: none (clean)

**Pass B enrichment** (2 changes):
- *smooth_logic* — added transition sentence "Building on the architecture above, training proceeds in two stages." between subsection opener and first procedural paragraph
- *add_detail* — named the optimizer schedule explicitly (was implicit)
  - Evidence added from: `architecture_spec.md §3.2`

### 04_results.tex

{... continue for all sections ...}

## Cascade Fixes

{Pass-A-driven cascades from `find_cascade.py`. E.g., "Fixed N=45 in Methods (cascade from F004 in Introduction)."}

## Pass B Surfaced Issues

See `_pass_b_issues.json` for the full structured list. Summary:

- 3 `tier1_gap` — facts the section needed that the blueprint had not allocated
- 1 `cite_gap` — claim that needs a citation; candidate key exists in bib but wasn't allocated to this section
- 1 `structure_proposal` — Discussion §5.1 should split into result vs. mechanism

These are flagged for user review; the next blueprint revision (or next review round's CP2) decides disposition.

## Unresolved Items

{List any flags that could not be fully resolved, e.g., requires manual review per Phase 4. Should be rare.}
```

## Output

1. **`step3_review_r{N}_triage.json`** — CP2 triage outcome (per-flag accept/override/dismiss). Written before any Pass A edit.
2. **`_dismissal_registry.json`** (at session root) — Appended with any new `dismiss` decisions.
3. **`step4_draft_v{N+1}/`** — Complete section set with both passes applied. Same file names as input (`01_introduction.tex` through `06_conclusion.tex`) plus the original `_sliding_window_state.json` carried forward.
4. **`step4_draft_v{N+1}/_section_context_<section>.json`** — Per-section Tier-1 manifest written by `build_section_context.py` at the start of each Phase 3 section. Six files (one per non-abstract section). Kept in the draft directory so verify_revision.py can audit Pass B's bounded-universe compliance.
5. **`step4_draft_v{N+1}/_revision_log.md`** — Per-subsection resolution + enrichment record (Phase 5).
6. **`step4_draft_v{N+1}/_pass_b_issues.json`** — Structured list of `tier1_gap` / `cite_gap` / `structure_proposal` / `passb_disagreement` items Pass B surfaced but did not resolve.
7. **`step4_draft_v{N+1}/_verify_report.json`** — Phase 4 automated verification report. Must show zero unresolved mechanical flags, zero regressions, and zero pass_b_violations before proceeding, or the revision log must explicitly justify each exception.
8. **Update `step0_session_config.json`**: set `current_step` to 4. Do not increment `review_round` — that happens when `journal-review` runs again.

After writing the outputs, present a summary to the user:

- **Pass A**: how many flags addressed by severity, top 3 most impactful Pass A changes, any cascade fixes
- **Pass B**: how many subsections touched, top 3 most impactful enrichments (with the source file each pulled from), word-count delta per section
- **Surfaced issues**: count of `tier1_gap` / `cite_gap` / `structure_proposal`; the most consequential one named explicitly so the user can decide whether to revisit blueprint allocation
- **Unresolved items**: any flags that could not be fully resolved
- **Recommendation**: "可以進行下一輪審閱" (ready for re-review) or "建議直接進入潤稿" (ready for polish) if both passes were clean and Pass B did not surface blocking issues

This sets up the iterative loop: if the user says "再審一輪", the revised draft goes back to `journal-review` (Step 3). If the user says "通過", it proceeds to `journal-polish` (Step 5).

## References

- `references/enrichment_protocol.md` — Pass B's complete rule book: what enrichment is allowed to do, what it is forbidden from doing, the bounded-universe contract, the four transformation goals, and the per-subsection log schema
- `scripts/build_section_context.py` — Tier-1 manifest builder; parses blueprint §5/§6/§7 and resolves all named artifacts against the upstream Research / Algorithm sessions; filters the bib down to just the keys allocated to the current section
- `scripts/verify_revision.py` — Phase 4 verifier; re-runs hard checks and audits Pass B's bounded-universe compliance + log coverage
- `scripts/find_cascade.py` — Cross-section ripple finder; used by Pass A's self-check (2c) and Pass B's per-subsection cascade check (3b)
