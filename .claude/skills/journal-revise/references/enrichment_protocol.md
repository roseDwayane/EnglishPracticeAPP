# Enrichment Protocol — Pass B (Subsection-Level Refinement)

This is the rule book for Pass B of `journal-revise`. After Pass A has applied every flag fix surgically, Pass B walks the whole manuscript section-by-section and subsection-by-subsection to make the prose carry more information. Pass B is the difference between "the draft no longer has obvious bugs" and "the draft is paper-ready prose".

Pass A is **flag is law**. Pass B is **blueprint is law + source is truth**. The two passes do not overlap — anything Pass A already touched stands as-is unless Pass B finds the post-flag-fix prose still carries less information than the section's allocated sources support.

## What Pass B is allowed to change

Four explicit transformation goals, in this priority order:

1. **補細節 (Add detail)** — Replace generic noun phrases with specific, sourced facts. "Our model performs well" → "Our model achieves F1=0.84 on the held-out test set (Claim ID C1)". The replacement fact must come from a file in this section's Tier-1 manifest.
2. **通邏輯 (Smooth logic)** — Add transition sentences between paragraphs / subsections so the argument flows. Tighten causal connectives ("therefore", "consequently", "to address this") so the reader can trace the Golden Thread without re-reading. Transitions are the only Pass B addition that does not require a new sourced fact — they are connective tissue, not new claims.
3. **查數字 (Verify numbers)** — Re-check every number, percentage, p-value, N, and citation against the source files. If a wrong number slipped through Pass A (e.g., the flag was about a different number), correct it. Log every correction even though Pass A "owns" flag fixes — Pass B is the last mechanical safety net before polish.
4. **增資訊密度 (Increase information density)** — Replace empty phrasings with load-bearing content. "There are several considerations" → name the considerations. "Recent work has explored this" → cite the two specific papers from the section's allocated bib subset. "Performance was measured" → name the metric, the protocol, the hardware.

## What Pass B is NOT allowed to do

| Forbidden | Why |
|-----------|-----|
| Add a fact whose source is not in this section's Tier-1 manifest | This is the anti-fabrication line. The manifest is the bounded universe Pass B can draw from; anything outside is hallucination — even if the fact is technically true. Surface a `tier1_gap` instead and let the user decide whether to expand the blueprint allocation. |
| Add a citation key not in the section's allocated bib subset | The blueprint allocates citations per section to balance density and avoid drift. Pulling a key the section was not allocated either undermines the balance or signals the blueprint is wrong — either way, surface it instead of silently adding. |
| Add a figure / table / equation reference not in the section's evidence mapping | Same reason. If Results §4.2 cites Fig 4 and Table 2 in the blueprint, Pass B cannot add `\ref{fig:6}` because it "would help here". |
| Re-litigate a Pass A flag decision | Pass A's resolution stands. If Pass B disagrees, log it as a `passb_disagreement` for the next round of `journal-review` — do not silently re-rewrite. |
| Change section / subsection structure (split, merge, reorder) | Structure was approved at Checkpoint 1. Restructuring at Pass B drifts the blueprint. Surface as `structure_proposal`. |
| Touch a Brick Layer rule violation | Methods doesn't get interpretation; Discussion doesn't get new limitations; Conclusion doesn't get new information. Pass B respects the same per-section profile that Step 2 drafts under. |
| "Improve" prose that is already accurate and load-bearing | Edits with no source-anchored payoff are noise. The minimum bar for any Pass B edit is "this addition is grounded in a specific source location and that grounding will appear in the per-subsection log". |

## The Tier-1 manifest is the bounded universe

Before entering Pass B for a section, run:

```bash
python scripts/build_section_context.py \
  --session-path <session_path> \
  --section <section_name> \
  --draft-dir <session_path>/step4_draft_v{N+1} \
  --output    <session_path>/step4_draft_v{N+1}/_section_context_<section>.json
```

The manifest output (`_section_context_<section>.json`) lists:
- `blueprint_excerpts.section_profile_§5` — tone/tense/hedging/word budget constraints
- `blueprint_excerpts.evidence_mapping_§6` — what artifacts the blueprint allocated
- `subsection_outline` — per-subsection thesis + evidence + transition plan
- `tier1_files_to_load[*]` — every preprocess / research / algorithm file the section may draw from
- `citation_keys_allocated` + `filtered_bib_entries` — only the bib entries this section is allowed to cite
- `adjacent_context.section_summaries` — summaries of sections that precede / follow in reading order

**Mandatory load order**: read every file under `tier1_files_to_load` BEFORE editing the first subsection in the section. The "whole picture" is the contract — Pass B's promise is that the LLM has loaded the complete bounded universe first, then refines locally.

If `unresolved_artifacts` is non-empty, the blueprint named a file the script could not locate. Stop, surface the unresolved list to the user, and either fix the path mapping or remove the unreachable artifact from the blueprint allocation. Do not proceed with a degraded manifest — Pass B's enrichment guarantees depend on the manifest being complete.

## The per-subsection refinement loop

Within a section, iterate subsections in **reading order** (e.g., §3.1 → §3.2 → §3.3 for Methods). Iterating in reading order — not writing order — is intentional: Pass B is about prose flow as the reader will encounter it.

For each subsection:

1. **Read the current `.tex` block** for the subsection (from `step4_draft_v{N+1}/{NN}_{section}.tex`, post-Pass A).
2. **Apply the four transformation goals** in priority order (補細節 → 通邏輯 → 查數字 → 增資訊密度), respecting the bounded universe.
3. **For every change, build a log entry** with:
    - `change_type`: one of `add_detail` / `smooth_logic` / `verify_number` / `increase_density`
    - `before_excerpt`: the exact prose being replaced (≤200 chars)
    - `after_excerpt`: the new prose (≤200 chars)
    - `evidence_added_from`: list of `{source_file, source_loc, fact}` for every new fact pulled in (empty list is allowed only for `smooth_logic`)
    - `cite_keys_added`: list of `\cite{}` keys added (must all be in `citation_keys_allocated`)
4. **Run the cascade check** for any factual change that crosses subsection boundaries:
    ```bash
    python scripts/find_cascade.py --query "<changed value>" \
      --draft-dir <session_path>/step4_draft_v{N+1} \
      --preprocess-dir <session_path>/step1_preprocess
    ```
    If the same value appears in another subsection with a different framing, propagate the fix and log as a cascade.

## When Pass B finds the manifest is wrong

Pass B routinely surfaces three failure modes. Handle each by recording — never by silently working around.

| Failure mode | What to record | Where |
|--------------|----------------|-------|
| `tier1_gap` — a needed fact exists in the upstream artifacts but was not allocated to this section in blueprint §6 | `{section, subsection_id, missing_fact, source_file_where_it_exists, why_it_helps}` | `_revision_log.md` → "Pass B Surfaced Issues" + `_pass_b_issues.json` |
| `cite_gap` — the section needs a citation but the bib subset doesn't include the right key | `{section, subsection_id, claim_being_supported, candidate_keys_in_bib}` | same |
| `structure_proposal` — Pass B would benefit from splitting / merging / reordering subsections | `{section, current_structure, proposed_structure, rationale}` | same |

These get surfaced to the user at the end of revise. If the user agrees, the next round can re-do blueprint allocation; if not, the issues stay open. Either way, Pass B does not silently violate the blueprint.

## Per-section depth budget

Pass B is allowed to grow a section's word count, but only within the section's `word_budget` from `step2_global_config.json` (matched against the blueprint section profile). If the section was already at budget after Pass A, Pass B's enrichment must be net-zero — additions matched by removal of empty/redundant phrasing. If the section was under budget after Pass A and the manifest supports it, Pass B can grow up to the section budget.

If after Pass B the section runs over budget, that is a regression — fall back to surgical removal of weak prose until under budget, prioritizing removal of phrasing that has no `evidence_added_from` anchor (i.e., the empty filler that motivated Pass B in the first place).

## Self-check after Pass B (per section)

Before moving to the next section in writing order:

1. **Every change has a log entry.** Diff `step2_draft_v{N}/{section}.tex` (or pre-Pass-B if Pass A modified it) against the post-Pass-B file; every diff hunk should map to either a Pass A flag entry or a Pass B subsection log entry. Untracked diffs are bugs.
2. **Every added cite key is in `citation_keys_allocated`.** Grep the new `.tex` for `\cite{...}` and check each key against the manifest's allocated set. Any extras are violations.
3. **No new `\ref{fig:*}` / `\ref{tab:*}` / `\ref{eq:*}` outside the blueprint allocation.** Same logic — cross-check against the section's evidence mapping.
4. **Brick Layer rules still hold for this section type.** Re-apply the relevant section's checklist from `journal-draft/references/brick_layer_rules.md`.
5. **Word count is within the section budget.**

If any check fails, fix before moving on. Cross-section issues get caught by `verify_revision.py` at the end of Pass B.

## Why this protocol exists

The first draft (`step2_draft_v1/`) was produced by the sliding window with each subsection seeing only its own slice of the blueprint and a narrow pass through the source files. That works for "get a complete first pass on the page" but produces hollow prose — the kind that uses three sentences to say what one specific number would say.

Pass B fixes that by giving the LLM the complete per-section context BEFORE refining each subsection. The sliding window's amnesia is gone; in its place, the bounded universe of the manifest. Within that universe, the LLM can fill in detail, smooth transitions, verify numbers, and densify prose — without ever stepping outside what the blueprint allocated.

The protocol's hard rules exist because "make the prose better" is, without them, a license to hallucinate. With them, Pass B becomes a disciplined densification of allocated sources — not a free rewrite.
