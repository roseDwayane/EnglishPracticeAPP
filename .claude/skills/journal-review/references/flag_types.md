# Flag Types Reference

Complete list of flag types used by journal-review, organized by review phase. Every flag carries an `origin` field (`automated_hard_check` | `ai_semantic_review` | `human`) so journal-revise can group flags by source at CP2 triage.

## Phase 3a: Automated Hard Checks (`origin: automated_hard_check`)

| Flag Type | Default Severity | Description |
|-----------|-----------------|-------------|
| `MISSING_CITATION` | major/minor | `\cite{Key}` in text has no matching entry in references.bib. Major if the claim depends on this citation for credibility; minor if it's a supplementary reference. |
| `ORPHAN_BIB_ENTRY` | minor | Entry exists in references.bib but is never `\cite{}`'d. Usually just cleanup, but could indicate a dropped paragraph. |
| `ORPHAN_FIGURE` | major | Figure listed in figure_catalog.md is never `\ref{}`'d in the manuscript. Every figure should earn its place. |
| `BROKEN_REF` | major | `\ref{fig:X}` or `\ref{tab:X}` has no corresponding `\label{}`. Will render as "??" in compiled PDF. |
| `NUMBER_MISMATCH` | critical/major | A numeric value in the text doesn't match the source data. Critical if it changes a substantive claim; major if it's a derived value the human should sanity-check. |
| `SYMBOL_CONFLICT` | minor/major | A math symbol is used across sections without a glossary definition, or with inconsistent meaning. Major if the conflicting meanings could confuse the reader. |
| `OVER_BUDGET` | minor/major | Section word count exceeds blueprint budget by >15%. Minor if 15-30% over; major if >30% over. |
| `UNDER_BUDGET` | minor | Section word count is <70% of budget. May indicate missing content. |
| `EQUATION_PLAN_MISMATCH` | major | A numbered equation in `equation_plan.md` is missing its `\label{eq:N}` in the draft, OR a planned `\eqref{}` cross-reference is absent in the target section. |
| `STRUCTURE_DEPTH_ASYMMETRY` | minor | Peer subsections at the same `\subsection{}` level with comparable word budgets (within 2×) have very different structural depth (≥1 level apart in `\subsubsection{}` count). Usually means a flat subsection was imported verbatim without the blueprint's planned decomposition. |
| `MISSING_FIGURE_FLOATS` | major | Aggregated flag: the draft is missing `\begin{figure}` / `\begin{table}` float environments entirely. Replaces what would otherwise be 10–30 individual BROKEN_REF / ORPHAN_FIGURE flags. |

## Phase 3a-Blueprint: Step 1 Contract Verification (`origin: automated_hard_check`)

These flags verify that Step 2 honored the contracts established in Step 1 preprocess artifacts. They are produced by `scripts/check_blueprint_consumption.py`.

| Flag Type | Default Severity | Description |
|-----------|-----------------|-------------|
| `CONTRIBUTION_DRIFT` | critical | Introduction's contribution paragraph and Conclusion's contribution paragraph diverge from blueprint §3 Contributions (string-similarity <0.85 OR item count mismatch). The paper's elevator pitch has shifted between sections. |
| `LIMITATION_NOT_IN_REGISTER` | major | Discussion §limitations or Conclusion §future-work introduces a limitation that is NOT in blueprint §4 Limitations Register. Improvised limitations cause over-/under-claiming and a Step 1↔Step 2 contract break. |
| `NEW_LIMITATION_INTRODUCED` | major | Same root cause as above but flagged when the new limitation appears for the first time in Conclusion (where no new content should appear at all). |
| `BASELINE_NAMING_INCONSISTENCY` | major | A baseline mentioned in Methods/Results/Discussion/Related Work uses a name that differs from `baselines_registry.md`'s canonical form (e.g., "ViT-Base" vs canonical "ViT-B/16"). |
| `ORPHAN_CLAIM_ID` | minor | A Claim ID is declared in `claims_map.md` but never referenced in the draft. Might be a planned but unwritten claim. |
| `PHANTOM_CLAIM_ID` | critical | A Claim ID referenced in the draft (or in `_sliding_window_state.json`) is NOT declared in `claims_map.md`. Fabrication risk — the claim has no recorded provenance. |
| `ACRONYM_FIRST_USE_VIOLATION` | minor | First use of an acronym in the draft does not match `acronyms_glossary.md` `first_use_form` (e.g., bare "EEG" instead of "electroencephalography (EEG)"), OR the acronym appears in a section earlier than its declared `first_section`. |

## Phase 3b: Scientific Claims Review (`origin: ai_semantic_review`)

| Flag Type | Default Severity | Description |
|-----------|-----------------|-------------|
| `HALLUCINATION` | critical | A quantitative claim in Results or Discussion has no data support whatsoever — the number or result was invented. This is the most serious flag. |
| `EXAGGERATION` | major | Data partially supports the claim but the text overstates it. E.g., "significant improvement" when p=0.08, or "outperforms all baselines" when it only beats 3 of 5. |
| `LOGIC_BREAK` | major | A later section contradicts or ignores something established in an earlier section. E.g., Methods describes 5 conditions but Results only reports 4. |
| `OVERCLAIM` | major | An interpretive claim (usually in Discussion) is stronger than the evidence warrants. E.g., using "demonstrates" when the evidence only "suggests". |
| `UNDERCLAIM` | minor | Evidence is strong but the language is unnecessarily hedged. This wastes the paper's impact — if you have p<0.001 with large effect size, say "demonstrates" not "may suggest". |

## Phase 3c: Adversarial Questioning (`origin: ai_semantic_review`)

| Flag Type | Default Severity | Description |
|-----------|-----------------|-------------|
| `EXPENDABLE` | minor | A paragraph doesn't contribute unique information — it's redundant, off-topic, or repeats what's already established elsewhere. Suggestion: cut, merge, or justify. |
| `CROSS_SECTION_INCONSISTENCY` | major | Claims don't align across sections. E.g., Introduction promises 4 contributions but Conclusion lists 3. Always includes quotes from both locations. |
| `VISUAL_TEXT_MISMATCH` | major | Text description of a figure/table doesn't match what the figure/table actually shows (per captions). E.g., text says "monotonically increasing" but figure shows a plateau. |
| `MISATTRIBUTION` | critical | A cited paper doesn't support the claim attributed to it. Only flagged when full text is available for verification. Credibility-destroying if caught by reviewers. |

## Phase 3f: Human Review Intake (`origin: human`)

These flag types are produced by `scripts/ingest_human_review.py`. All carry `default_decision: "accept"` because the human is the source of truth — triage at CP2 still shows them but does not require re-confirmation.

| Flag Type | Default Severity | Description |
|-----------|-----------------|-------------|
| `HUMAN_SUGGESTION` | major | Generic catch-all when the comment doesn't fit a more specific type. Use the `instruction` field as the literal task. |
| `HUMAN_REWRITE_REQUEST` | major | Human asked for a specific rewrite/rephrase. The `instruction` describes the desired wording or direction. |
| `HUMAN_QUESTION` | major | Human asked a question rather than dictating a fix. Reviser must answer in the prose (or in a footnote/comment) — not silently rewrite. |
| `HUMAN_CITATION_FEEDBACK` | major | Human flagged a citation issue: missing key, wrong key, irrelevant citation, or a paper that should be cited but isn't. |
| `HUMAN_NUMBER_FEEDBACK` | critical | Human disputes a number. Treat as critical because the human knows the source data better than the LLM. `evidence_expected` should carry the corrected value. |
| `HUMAN_VISUAL_FEEDBACK` | major | Human flagged a figure or table issue: caption wrong, axis label missing, panel ordering, etc. |
| `HUMAN_OVERCLAIM` | major | Human flagged language as too strong relative to evidence. Soften per `instruction`. |
| `HUMAN_MISSING_CONTENT` | major | Human said something is missing (a paragraph, a discussion of X, a comparison to Y). Reviser must add the requested content. |
| `DISMISS_AUTO_FLAG` | (n/a) | Special type: human is dismissing a previously-raised auto/AI flag. The reviser does NOT fix anything; instead, journal-revise writes the dismissal into the registry. `signature_key` must match the original flag's signature. |

## Severity Decision Guide

When the default severity isn't clearly right, use this rubric:

- **Critical**: Would a reviewer reject the paper based on this alone? Would it damage the authors' credibility? (Wrong numbers, fabricated claims, misattributed citations, contribution drift)
- **Major**: Would a reviewer flag this in their report and require revision? Does it weaken the paper's argument? (Logical inconsistencies, broken references, overclaims, baseline naming)
- **Minor**: Would a careful reader notice this but not reject over it? Is it a style/completeness issue? (Budget overruns, orphan bib entries, underclaims, expendable paragraphs, structure depth asymmetry)

Context matters: a `MISSING_CITATION` for "EEG is widely used in neuroscience" is minor (common knowledge). A `MISSING_CITATION` for "Smith et al. showed that X outperforms Y" is major (specific attributable claim).

## Origin Field Conventions

Every flag must carry one of:

- `"automated_hard_check"` — produced by `scripts/hard_checks.py` or `scripts/check_blueprint_consumption.py`
- `"ai_semantic_review"` — produced by the LLM during Phase 3b/3c
- `"human"` — produced by `scripts/ingest_human_review.py`

Why this matters at CP2 triage:
- `automated_hard_check` flags are deterministic — the human reviews each one and decides accept/dismiss/override.
- `ai_semantic_review` flags depend on LLM judgment — the human reviews them with extra scrutiny because false positives are more common.
- `human` flags are pre-accepted (`default_decision: "accept"`) — the triage UI shows them for visibility but does not require confirmation.

The `origin` field is also written into the dismissal registry, so revise-time dismissals know whether they're silencing a deterministic check or an LLM judgment call.
