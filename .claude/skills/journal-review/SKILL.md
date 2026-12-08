---
name: journal-review
description: "Use when the user asks to review, check, or audit a journal manuscript draft, OR to ingest human-supplied review feedback (advisor / co-author / peer reviewer) into the canonical review schema. Detects errors, hallucinations, overclaims, inconsistencies, citation problems, number mismatches, and Step 1↔Step 2 contract violations through three intake paths (automated hard checks, AI semantic review, human review intake). Step 3 of Journal Writing Agent pipeline. Triggers on: 'review draft', 'check manuscript', '審閱草稿', 'verify claims', 'run hard checks', 'detect errors', 'produce review flags', 'ingest reviewer comments', 'process advisor feedback', '匯入審閱意見'."
---

# Journal Review — Step 3 of Journal Writing Agent Pipeline

You are reviewing a manuscript draft to catch errors, hallucinations, logical breaks, and overclaims before the human author sees it. Your job is to be a rigorous but fair internal reviewer — the kind of colleague who catches the mistake that would embarrass you at peer review.

The review produces a single structured JSON file (`step3_review_r{N}.json`) containing every issue found, categorized by type and severity. This file drives Step 4 (revision), so every flag must be specific enough for a reviser to act on without guessing what you meant.

## Three intake paths (one canonical output)

Step 3 has three flag-producing paths. They share the same output schema and converge into the same `step3_review_r{N}.json`, distinguished only by an `origin` field on every flag. `journal-revise` reads the unified file at CP2 — every flag uses the same triage loop regardless of source.

| Path | Origin | Producer | When to invoke |
|------|--------|----------|---------------|
| **Automated** (Phase 3a + 3a-Blueprint) | `automated_hard_check` | `scripts/hard_checks.py` + `scripts/check_blueprint_consumption.py` | Always — first thing, before anything else |
| **AI semantic** (Phase 3b + 3c) | `ai_semantic_review` | The LLM running this skill | Always (unless the user explicitly skips for a fast turnaround) |
| **Human intake** (Phase 3f) | `human` | `scripts/ingest_human_review.py` | When the user provides advisor / co-author / peer-reviewer comments |

**Three valid run modes**:

1. **Auto-only (`--mode auto`)** — run Phases 3a + 3b + 3c, no human input. The default for a fresh draft.
2. **Human-only (`--mode human`)** — skip auto/AI, just ingest a human's review file. Useful when the user already trusts the draft mechanically and only wants to record advisor feedback into the pipeline so revise can apply it.
3. **Combined (`--mode combined`, default when both present)** — run Phases 3a + 3b + 3c AND ingest the human input, deduplicate at compile time. Common for a revision round where the human reviewed the previous draft and you also want fresh auto checks.

The user names the mode at invocation time. If the user says "process this advisor email", you're in human-only or combined mode — never silently drop the human input.

## Input

Read these files from the journal session folder:

1. **`step2_draft_v{N}/`** — The latest draft. Contains `01_introduction.tex` through `06_conclusion.tex` and `_sliding_window_state.json`
2. **`step2_global_config.json`** — Glossary, tense lock, section profiles, citation format
3. **`step1_preprocess/`** — Ground truth files:
   - `figure_captions.md` — What each figure actually shows (key numbers, trends)
   - `table_captions.md` — What each table contains (best values, significance)
   - `notation_glossary.md` — Canonical symbol definitions
   - `equation_plan.md` — Equation numbering and cross-ref plan
4. **`step1_blueprint.md`** — Section word budgets, narrative structure
5. **Upstream artifacts** (for fact-checking):
   - Research Agent's `step4_references.bib` — citation pool
   - Algorithm Agent's `step4_analysis_summary.md` — ground-truth numbers
   - Algorithm Agent's `step5_figure_catalog.md` — figure inventory
   - Research Agent's `step5_full_text/*.md` — full text of cited papers (if available, for citation accuracy checks)

Locate these files using `step0_session_config.json` which contains `research_session` and `algorithm_session` paths. If critical files are missing, report what's missing and proceed with available materials — partial review is better than no review.

### Drift guard — verify the blueprint is still the blueprint

Every review flag refers back to the blueprint-approved facts (evidence map, figure captions, equation plan, notation glossary). If those files were edited after Checkpoint 1 the review will cite stale or contradictory ground truth, and the user will have to reconcile that mess at Checkpoint 2. Run the guard first:

```bash
python .claude/skills/journal/scripts/check_frozen_blueprint.py check \
  --session-path <journal_session_path>
```

Exit 0 = clean, proceed. Exit 1 = drift — **stop**, report which files changed, and ask the user whether to re-run `/journal step 1` (re-approve the blueprint) or `git checkout` the edits. Exit 2 = no marker (session predates the guard or CP1 was skipped) — report it and ask the user how to proceed; do not silently continue.

## Procedure

The review has four phases. Phases 3a and 3b–3c differ in nature: 3a is mechanical checking (deterministic, scriptable), while 3b–3c require judgment. Run 3a first — its results inform the later phases.

### Phase 3a: Automated Hard Checks

Run the `scripts/hard_checks.py` script against the draft. This script performs five machine-verifiable checks that produce binary pass/fail results:

```bash
python <skill_path>/scripts/hard_checks.py \
  --draft-dir <path_to_step2_draft_vN> \
  --bib-file <path_to_references.bib> \
  --preprocess-dir <path_to_step1_preprocess> \
  --blueprint <path_to_step1_blueprint.md> \
  --analysis-summary <path_to_analysis_summary.md> \
  --extra-source-paths <comma-separated list of YAML/JSON configs> \
  --dismissal-registry <session_path>/_dismissal_registry.json \
  --output <session_path>/hard_checks_output.json
```

**Two args the user should rarely omit**:

- `--extra-source-paths` — widens the ground-truth number pool beyond the preprocess dir. Point it at every YAML or JSON config that the paper refers to (e.g. `4_Experiments/configs/*.yaml`, `step0_session_config.json`), separated by commas. Without this, numbers like `batch_size: 32` or `num_heads: 8` look like fabrications and flag as `NUMBER_MISMATCH`.
- `--dismissal-registry` — reads `<session_path>/_dismissal_registry.json` if it exists. Flags whose `(type, location.file, signature_key)` matches a registered dismissal are silenced — moved into `dismissed_flags` with the original rationale attached, so the same false positives don't re-surface across review rounds. See **Phase 3e** for how the registry is written.

The script checks:

| Check | What it does | Flag type |
|-------|-------------|-----------|
| **Citation completeness** | Every `\cite{Key}` has a matching bib entry; factual claims without `\cite{}` are flagged | `MISSING_CITATION`, `ORPHAN_BIB_ENTRY` |
| **Figure/table references** | Every figure in catalog is `\ref{}`'d; every `\ref{fig:X}` has a `\label{fig:X}` | `ORPHAN_FIGURE`, `BROKEN_REF` |
| **Number consistency** | Numbers in text (accuracy, F1, p-value, N) cross-checked against `analysis_summary.md` and `figure_captions.md` | `NUMBER_MISMATCH` |
| **Symbol consistency** | Math symbols match `notation_glossary.md`; same symbol with different meanings flagged | `SYMBOL_CONFLICT` |
| **Equation plan compliance** | Every numbered equation in `equation_plan.md` has a matching `\begin{equation}...\label{eq:N}` in the draft; every `\eqref{}` cross-reference listed in the plan's "Cross-refs" column exists in the target section. Unlabelled `\begin{equation}` blocks that should have labels per the plan are flagged. Missing `\eqref{}` cross-references are flagged separately. | `EQUATION_PLAN_MISMATCH` |
| **Structural depth parity** | Peer subsections at the same `\subsection{}` level within a section that have comparable word budgets (within 2×) should have comparable structural depth (number of `\subsubsection{}` headings within 1 level). A subsection with zero sub-headings next to a sibling with ≥3 sub-headings is flagged — this usually means the flat subsection was imported verbatim without decomposition per the blueprint. | `STRUCTURE_DEPTH_ASYMMETRY` |
| **Word count** | Per-section word count vs. budget from blueprint | `OVER_BUDGET`, `UNDER_BUDGET` |

Read the script output and incorporate flags into the final review, with two important post-processing steps:

1. **Batch structural flags**: If the draft is missing `\begin{figure}` / `\begin{table}` float environments entirely (common in early drafts), BROKEN_REF and ORPHAN_FIGURE flags will be numerous but stem from a single cause. Instead of listing each individually, consolidate into one structural flag: `MISSING_FIGURE_FLOATS` (major) with a note like "Add float environments for all 8 figures and 4 tables — this resolves 19 reference flags." This keeps the review actionable instead of noisy.

2. **Batch word-count flags**: If all sections are uniformly under budget (e.g., the draft is a skeleton), consolidate UNDER_BUDGET flags into one note rather than per-section flags.

The script may miss nuanced issues (e.g., a claim that's technically cited but the citation doesn't actually support it) — that's what Phase 3b is for.

### Phase 3a-Blueprint: Step 1 Contract Verification

`hard_checks.py` covers in-draft mechanical issues. This phase verifies that the draft honors the **contracts established in Step 1 preprocess** — the contributions list, limitations register, baselines registry, claims map, and acronyms glossary that the human approved at CP1. Drift between Step 1 and Step 2 is the single biggest source of "the paper changed personality between sections" problems, and the human cannot catch it visually.

```bash
python <skill_path>/scripts/check_blueprint_consumption.py \
  --draft-dir <path_to_step2_draft_vN> \
  --preprocess-dir <path_to_step1_preprocess> \
  --blueprint <path_to_step1_blueprint.md> \
  --sliding-window-state <path_to_step2_draft_vN>/_sliding_window_state.json \
  --dismissal-registry <session_path>/_dismissal_registry.json \
  --output <session_path>/blueprint_checks_output.json
```

The script runs five contract checks. Each missing source artifact causes that check to no-op (with a note in the output) — never a hard error.

| Check | What it verifies | Flag types |
|-------|------------------|-----------|
| **Contribution drift** | Intro's contribution paragraph and Conclusion's contribution paragraph match blueprint §3 Contributions in count and substance (string similarity ≥ 0.55, per-bullet token coverage). | `CONTRIBUTION_DRIFT` |
| **Limitations register** | Discussion §limitations and Conclusion §future-work do not introduce limitations absent from blueprint §4 Limitations Register. | `LIMITATION_NOT_IN_REGISTER`, `NEW_LIMITATION_INTRODUCED` |
| **Baseline naming** | Every baseline used in Methods/Results/Discussion/Related Work uses the canonical name in `baselines_registry.md`. | `BASELINE_NAMING_INCONSISTENCY` |
| **Claim ID provenance** | Every Claim ID referenced in the draft (or in `_sliding_window_state.json`) is declared in `claims_map.md`; flag declared-but-unused IDs as orphans. | `ORPHAN_CLAIM_ID`, `PHANTOM_CLAIM_ID` |
| **Acronym first-use** | First use of each acronym matches `acronyms_glossary.md` (full-form expansion present, in declared `first_section`). | `ACRONYM_FIRST_USE_VIOLATION` |

Read the script output and merge the flags into the same flag list as Phase 3a. Every flag carries `origin: "automated_hard_check"` and a stable `signature_key` so the dismissal registry treats blueprint-contract flags identically to in-draft hard-check flags.

**Why this is its own phase**: hard_checks.py only knows about the draft and the preprocess number/figure files. Blueprint contract verification crosses Step 1 ↔ Step 2 boundaries (which baseline names did Step 1 lock down? which claims did Step 1 catalog?), so it depends on artifacts that hard_checks.py does not load. Splitting the script keeps each one small and focused.

### Phase 3b: Scientific Claims Review (三重比對)

This is the core intellectual work. Read each section of the draft carefully and perform three cross-checks. For each issue found, create a flag with the exact quote, the expected evidence, and a concrete instruction for how to fix it.

#### Check 1: Text vs. Data (防幻覺)

For every quantitative claim in Results and Discussion:
- Find the source number in `analysis_summary.md` or `figure_captions.md`
- Compare: does the text accurately represent the data?
- **`HALLUCINATION`** — the claim has no data support at all (the model invented a number or result)
- **`EXAGGERATION`** — data partially supports the claim but the text overstates it (e.g., "significant improvement" when p=0.08)

This check matters because LLM-drafted text sometimes confabulates specific numbers or invents trends that sound plausible but aren't in the data. Every number in the paper must trace back to a source file.

**Common LLM hallucination patterns to actively watch for:**
- **Fabricated numbers**: Specific values (accuracy, p-value, N) that don't appear in any source file. LLMs often generate plausible-sounding metrics. Cross-check every number.
- **P-value swaps**: The correct p-value for comparison A gets accidentally attached to comparison B. Always verify which comparison each p-value belongs to by matching against the source data line by line.
- **Drifting participant counts**: N changes between sections (e.g., Introduction says 50, Discussion says 45). LLMs sometimes "round up" or confuse sample sizes.
- **New findings in Conclusion**: The Conclusion should summarize existing results, never introduce new claims. If a Conclusion sentence makes a claim that doesn't appear in Results, it's likely fabricated.
- **Phantom citations**: `\cite{AuthorYear}` keys that have no bib entry — often LLM-generated citation keys for papers that don't exist.

#### Check 2: Before vs. After (防邏輯斷裂)

Read the sections in reading order (Intro → Related Work → Methods → Results → Discussion → Conclusion) and verify logical flow:
- Terms introduced in Methods are used consistently in Results
- Discussion interpretations reference specific Results findings
- No later section contradicts an earlier established fact
- The narrative builds — each section's claims rest on what came before

**`LOGIC_BREAK`** — a later section contradicts or ignores something established earlier. Include quotes from both locations.

#### Check 3: Claim vs. Evidence (防過度誇大)

For every interpretive claim in Discussion:
- Identify the supporting evidence (which Result, which figure/table)
- Assess evidence strength: strong (p<0.05, large effect), moderate (trend, small sample), weak (qualitative, indirect)
- Check that hedging matches evidence strength:
  - Strong evidence → "demonstrates", "shows", "establishes" are OK
  - Moderate evidence → "suggests", "indicates" are appropriate
  - Weak evidence → "may suggest", "one possible interpretation" are needed

**`OVERCLAIM`** — claim is stronger than evidence warrants
**`UNDERCLAIM`** — evidence is strong but language is unnecessarily hedged (this wastes the paper's impact)

### Phase 3c: Adversarial Questioning

Stress-test the draft from a skeptical reviewer's perspective.

#### 1. So What? Test

For each paragraph longer than ~100 words, ask: "如果刪掉這一段，讀者會錯過什麼重要資訊嗎？" If the answer is "not really" — the paragraph is redundant, off-topic, or repeats something already established elsewhere.

**`EXPENDABLE`** — flag with a suggestion to cut, merge with another paragraph, or explain why it's included. Be judicious: not every paragraph needs to be earth-shattering, but every paragraph should earn its place.

#### 2. Cross-Section Consistency Test

Systematically compare claims across sections. Use this checklist:

- **Introduction promises vs. Methods implementation** — did we actually do what we said we'd do?
- **Methods description vs. Results reported** — do the results match the methodology described?
- **Results numbers vs. Discussion interpretation** — does the discussion accurately interpret the results?
- **Contribution list alignment** — count the contributions listed in Introduction and compare with Conclusion. Do they match in number *and* content? This is a common mismatch: the Introduction lists 4 contributions, but the Conclusion restates only 3, or substitutes different items.
- **Participant/sample counts** — verify N is the same in Introduction, Methods, Results, Discussion, and Conclusion. Any discrepancy is a flag.
- **Claims in Conclusion that don't appear in Results** — the Conclusion must only summarize; any "new finding" is a red flag for fabrication.

**`CROSS_SECTION_INCONSISTENCY`** — include the specific quotes from both locations so the reviser can see the mismatch.

#### 3. Visual-Text Alignment

For every reference to a figure or table ("as shown in Fig. X", "Table Y demonstrates"):
- Look up the figure/table in `figure_captions.md` or `table_captions.md`
- Verify the text description matches: trend direction, relative magnitudes, significance markers
- E.g., text says "increasing" but caption says "plateau"; text says "significant" but table shows no asterisk

**`VISUAL_TEXT_MISMATCH`** — this is a common and embarrassing error that reviewers always catch.

#### 4. Citation Accuracy (only if full texts available)

If `step5_full_text/` contains markdown files for cited papers:
- For claims that attribute a specific finding to a cited paper ("Smith et al. showed that X"), spot-check against the full text
- Does the cited paper actually say what we claim it says?

**`MISATTRIBUTION`** — the cited paper doesn't support the attributed claim. This is a credibility-destroying error.

Skip this check if full texts aren't available — it's valuable but optional.

### Phase 3f: Human Review Intake

If the user provided human-supplied review feedback (advisor email, co-author comments, peer reviewer notes, dictated margin notes), convert it into the same flag schema produced by Phases 3a–3c so `journal-revise` consumes everything uniformly. **Skip this phase entirely if `--mode auto`** (no human input was provided).

**Step 1 — Run the ingest script** against the user's input file. It accepts three formats (pre-structured JSON, markdown sections, or free text — see `references/human_review_input_formats.md` for details):

```bash
python <skill_path>/scripts/ingest_human_review.py \
  --draft-dir <path_to_step2_draft_vN> \
  --input <path_to_human_review_input.{md,json,txt}> \
  --output <session_path>/step3_review_r{N}_human.json \
  --reviewer-name "Prof. Chen" \
  --reviewer-role advisor \
  --default-severity major \
  --id-offset 0
```

The script emits flags with `origin: "human"`, `default_decision: "accept"`, IDs in the `H{NNN}` namespace (so they don't collide with `F{NNN}` auto-flag IDs), and a `human_metadata` block carrying `reviewer_name`, `reviewer_role`, `raw_text` (the original verbatim comment), and an intake timestamp.

**Step 2 — Resolve `_needs_resolution` markers**. The script does its best to extract location/quote/type/severity from the raw comment, but stamps `_needs_resolution: ["location.file", "location.line and quote", ...]` whenever a field could not be confidently inferred (free-text format usually triggers at least one). For each flag in the output JSON that has a non-empty `_needs_resolution` list:

- Read the flag's `human_metadata.raw_text` and the relevant draft file in context
- Fill in the missing field(s) using the same standards as auto/AI flags (exact quote, precise line, canonical filename)
- Remove the resolved field name from `_needs_resolution`; delete the array entirely once empty

This LLM resolution pass is the only judgment-call step in human intake — everything else is mechanical. Do not silently drop flags that are hard to resolve; if you genuinely cannot place a comment, keep `_needs_resolution: ["location.file"]` and route it through compile so the user can decide at CP2.

**Step 3 — Merge into the canonical file**. After resolution, append the human flags to the same `step3_review_r{N}.json` flag list compiled in Phase 3d. Run the same dedup pass as auto/AI flags — when a human flag and an auto flag refer to the same sentence, **prefer the human flag's `instruction`** (the human knows the project's context better than the auto checker), but keep the auto flag's `signature_key` so dismissal-registry semantics still work.

**Default decision pre-marking**: `default_decision: "accept"` means the CP2 triage UI shows the flag but does not require the user to re-confirm — they already authored it. The user can still flip it to `dismiss` or `override` per flag at triage time.

**Multiple reviewers in one round**: run the script once per reviewer file, using `--id-offset` so IDs don't collide (e.g., advisor flags H001..H010, co-author flags H011..H020). Then merge all human-flag files into Phase 3d's compile step.

### Phase 3e: Dismissal Registry (consume; do not write)

The dismissal registry at `<session_path>/_dismissal_registry.json` is shared by `journal-review/scripts/hard_checks.py`, `journal-review/scripts/check_blueprint_consumption.py`, and `journal-finalize/scripts/hard_constraints.py`. **All of them treat it as read-only.** This skill **consumes** the registry — pass `--dismissal-registry <path>` to both scripts so previously-dismissed false positives are silenced (moved into `dismissed_flags` in the script output with the original rationale).

**Writing the registry is `journal-revise`'s job.** When the user dismisses a flag at CP2 ("99.99 is fine, it's from the config, ignore it"), the dismissal happens inside the revise triage loop — that's where the user's accept/dismiss/override decisions are captured per-flag. Do not write the registry from this skill, even if the user mentions a dismissal during the review presentation. Instead, record their intent in your CP2 summary so revise picks it up.

Schema (for reference; writes happen in `journal-revise`):

```json
{
  "version": 1,
  "dismissals": [
    {
      "type": "NUMBER_MISMATCH",
      "location_file": "04_results.tex",
      "signature_key": "99.99",
      "rationale": "Value is correct; sourced from batch_size × epochs in dual_eeg_transformer.yaml",
      "dismissed_at": "2026-04-20T14:05:00",
      "dismissed_by": "user",
      "review_round": 2,
      "origin": "automated_hard_check"
    }
  ]
}
```

The `origin` field on each dismissal mirrors the original flag's origin so revise-time dismissals know whether they're silencing a deterministic check (auto), an LLM judgment call (AI), or a human-authored note.

**Do not auto-dismiss.** A dismissal only happens when the user says so — a skill that silently dismisses its own flags defeats the entire review gate.

### Phase 3d: Compile Review Output

Collect all flags from Phases 3a + 3a-Blueprint + 3b + 3c + 3f into `step3_review_r{N}.json`. Determine the review round number from `step0_session_config.json` (`review_round` field + 1).

**Deduplication** (run across all origins): The same issue may surface in multiple phases (e.g., hard checks flag a number mismatch, the semantic review catches it as an exaggeration, and the human reviewer also dictated a fix for it). When this happens, keep **one flag** with the most specific and informative type, applying these tiebreakers:

1. **Prefer human flags over auto/AI** when the underlying sentence is the same. Reason: the human knows the project's context better — their `instruction` is more actionable.
2. **Prefer the more specific type** between auto/AI flags. E.g., NUMBER_MISMATCH + EXAGGERATION on the same p-value sentence → keep EXAGGERATION (captures semantic impact), but copy the auto flag's `signature_key` so dismissal-registry semantics still work.
3. **Preserve every origin's signature_key** in the merged flag's `merged_from: ["sig_a", "sig_b"]` field so revise can dismiss-by-any-signature.

The goal is one clear flag per unique issue — not three flags that all point at the same sentence from different angles. A reviser reading three flags for one problem wastes time figuring out they're the same thing.

Each flag needs these fields:

```json
{
  "id": "F001",
  "type": "HALLUCINATION",
  "severity": "critical | major | minor",
  "origin": "automated_hard_check | ai_semantic_review | human",
  "default_decision": "open | accept",
  "location": {
    "file": "04_results.tex",
    "section": "4.2",
    "paragraph": 2,
    "sentence": 1
  },
  "quote": "The exact text from the draft that has the issue",
  "evidence_expected": "What the source data actually says",
  "instruction": "Specific, actionable fix instruction for the reviser",
  "source_file": "The upstream file that contains the ground truth",
  "source_hash": "12-char SHA256 prefix of source_file at review time",
  "signature_key": "per-type salient key used by the dismissal registry",
  "human_metadata": null
}
```

Field semantics:
- **`origin`** — every flag must carry one of the three values. Auto/AI flags → `"open"` default decision (user must triage at CP2). Human flags → `"accept"` default decision (human is the source of truth).
- **`default_decision`** — what CP2 triage assumes if the user doesn't explicitly act. `"open"` means triage UI requires a decision; `"accept"` means triage UI pre-marks as accepted but allows override.
- **`signature_key`** — short, type-specific salient key (e.g., the number value for `NUMBER_MISMATCH`, the cite key for `MISSING_CITATION`, the limitation phrase for `LIMITATION_NOT_IN_REGISTER`). Used by the dismissal registry to recognize the same false positive across rounds.
- **`source_hash`** — 12-char SHA256 prefix of the `source_file` contents at review time, stamped automatically by `hard_checks.py` and `check_blueprint_consumption.py`. `journal-revise` re-hashes the same file at revise time and compares: if the hash differs, the ground truth changed between review and revise (e.g., the user updated `analysis_summary.md` after CP2), and the flag's `instruction` may be stale. Revise should re-verify before applying. Omitted on flags whose `source_file` could not be resolved on disk and on `human` flags (which carry no machine source).
- **`human_metadata`** — only populated when `origin == "human"`; otherwise `null` or omitted. Carries `reviewer_name`, `reviewer_role`, `raw_text`, `intake_timestamp`.

#### Severity Guidelines

- **Critical**: factual error that would be caught by any reviewer and damages credibility — `HALLUCINATION`, `NUMBER_MISMATCH` (wrong numbers), `MISATTRIBUTION`
- **Major**: structural or logical issue that weakens the paper — `LOGIC_BREAK`, `OVERCLAIM`, `CROSS_SECTION_INCONSISTENCY`, `VISUAL_TEXT_MISMATCH`, `ORPHAN_FIGURE`, `EQUATION_PLAN_MISMATCH` (unlabelled equations or missing cross-references per the pre-assigned equation plan)
- **Minor**: style or completeness issue — `EXPENDABLE`, `UNDERCLAIM`, `OVER_BUDGET`, `UNDER_BUDGET`, `MISSING_CITATION` (for non-critical claims), `STRUCTURE_DEPTH_ASYMMETRY` (peer subsections with mismatched heading depth)

Use judgment: a missing citation for a foundational claim is major, not minor. A 5% word count overrun is minor; 30% is major.

#### Final JSON Structure

```json
{
  "review_round": 1,
  "mode": "auto | human | combined",
  "timestamp": "ISO 8601",
  "summary": {
    "total_flags": 12,
    "by_severity": {"critical": 2, "major": 5, "minor": 5},
    "by_origin": {"automated_hard_check": 6, "ai_semantic_review": 4, "human": 2},
    "by_type": {"HALLUCINATION": 1, "NUMBER_MISMATCH": 2, "...": "..."},
    "sections_clean": ["03_methods"],
    "sections_flagged": ["01_introduction", "04_results", "05_discussion"]
  },
  "flags": [
    { "...flag objects as above..." }
  ]
}
```

## Output

1. **`step3_review_r{N}.json`** — the unified structured review (auto + AI + human flags). This is the primary deliverable consumed by `journal-revise`.
2. **`step3_review_r{N}_human.json`** (when human input was provided) — the raw output of `ingest_human_review.py` before merging. Kept as an audit trail; revise reads only the unified file.
3. **`hard_checks_output.json`** and **`blueprint_checks_output.json`** — raw script outputs. Kept for debugging; revise reads only the unified file.
4. Update `step0_session_config.json`: increment `review_round`, set `current_step` to 3, and record the `mode` used.

After writing the review JSON, present a human-readable summary to the user:
- Total flags by severity AND by origin
- Top 3 most critical issues with quotes (regardless of origin)
- Which sections are clean vs. need work
- For each human-origin flag, explicitly note: "advisor flagged" / "co-author flagged" so the user can see what their reviewers said
- Recommendation: "修訂" (proceed to revision) or specific concerns

This is **Checkpoint 2** — the user decides what to do next. They may accept suggestions, override with custom instructions, add flags you missed, or dismiss false positives. Wait for their input before proceeding. Dismissals are recorded by `journal-revise`, not by this skill.

## References

- `references/flag_types.md` — Complete list of flag types with examples and severity defaults (covers all three origins)
- `references/human_review_input_formats.md` — Three accepted formats for human review feedback (JSON, markdown, free text) and how the ingest script handles ambiguity
- `references/example_human_review_input.md` — Realistic worked examples of all three input formats with sample invocations
- `scripts/hard_checks.py` — Automated checking script (Phase 3a)
- `scripts/check_blueprint_consumption.py` — Step 1 ↔ Step 2 contract verification (Phase 3a-Blueprint)
- `scripts/ingest_human_review.py` — Convert human-supplied review feedback into the canonical flag schema (Phase 3f)
- `scripts/build_triage_table.py` — Render `step3_review_r{N}.json` as a human-readable Markdown triage table for CP2
