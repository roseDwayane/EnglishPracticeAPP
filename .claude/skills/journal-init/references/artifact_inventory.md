# Artifact Inventory Reference

Complete list of upstream artifacts the Journal Writing Agent pipeline expects, with severity (critical vs. optional), structured `consumed_by` tags, and per-artifact deep-check (`health`) rules.

## From Research Session

| Key | Path | Severity | `consumed_by` (dotted ids) | Health rule |
|---|---|---|---|---|
| `sota_review` | `step6_sota_review.md` | critical | `blueprint`, `draft.intro`, `draft.related_work`, `draft.discussion`, `review.consistency` | size > 4KB; contains ≥3 thematic headings |
| `gap_analysis` | `step7_gap_analysis.md` | critical | `blueprint`, `draft.intro` | size > 1KB; contains ≥1 explicit gap statement |
| `hypothesis` | `step8_hypothesis_specification.md` | critical | `blueprint`, `draft.intro`, `draft.methods` | contains H1/H2/… or `## Hypothesis` heading |
| `journal_recommendations` | `step8_journal_recommendations.md` | optional | `init.target_journal` | size > 500B |
| `references_bib` | `step4_references.bib` | critical | `draft.intro`, `draft.related_work`, `draft.discussion`, `review.citations`, `finalize.bib_prune` | parse @entry; `entry_count` field on `health`; ≥10 = ok, <10 = sparse, 0 = empty |
| `citation_keys` | `step4_citation_keys.md` | optional | `review.citations` | size > 200B |
| `full_text` | `step5_full_text/` | optional | `review.deep_citations` | list `*.md` filenames; cross-check against bib citation keys; report `coverage: "M/N keys"` |
| `intro_draft` | `step9_manuscript/01_intro.tex` | optional | `draft.intro_validation` | size > 1KB; contains `\cite{` |
| `related_work_draft` | `step9_manuscript/02_relatedwork.tex` | optional | `draft.related_work_validation` | size > 1KB; contains `\cite{` |

## From Algorithm Session

| Key | Path | Severity | `consumed_by` (dotted ids) | Health rule |
|---|---|---|---|---|
| `architecture_spec` | `step1_architecture_spec.md` | critical | `blueprint.pseudocode`, `blueprint.notation`, `draft.methods` | size > 2KB; contains ≥1 fenced code block or math block |
| `ablation_matrix` | `step1_ablation_matrix.md` | critical | `draft.methods`, `draft.results` | parses as Markdown table or YAML list; ≥1 row |
| `analysis_summary` | `step4_analysis_summary.md` | critical | `draft.results`, `draft.discussion`, `review.numbers` | size > 2KB; contains ≥1 numeric value |
| `figure_catalog` | `step5_figure_catalog.md` | critical | `blueprint.figures`, `draft.*` (any section with figures) | parse figure rows; `figure_count` on `health`; cross-check against `figures_dir` file count |
| `experiment_report` | `step6_experiment_report.md` | critical | `draft.results`, `draft.discussion`, `review.consistency` | size > 5KB |
| `figures_dir` | `8_Manuscript/figures/` (project root) | critical | `draft.figures`, `finalize.latex_package` | count files with extensions {pdf,png,jpg,jpeg,eps,svg}; `file_count` on `health` |

## Severity Semantics

- **critical**: Downstream cannot proceed meaningfully without this artifact. If missing → `artifacts.critical_missing[]`. Downstream skills SHOULD refuse to run until resolved.
- **optional**: Downstream adapts or skips related checks. Missing → `artifacts.warnings[]`.

## `consumed_by` Vocabulary

Dotted ids identify which downstream step + sub-stage consumes this artifact. Lets each downstream skill filter "what do I actually need" without re-parsing the spec.

| Prefix | Meaning |
|---|---|
| `init.*` | Read by Step 0 itself (e.g., `init.target_journal`) |
| `blueprint`, `blueprint.<sub>` | Step 1; sub: `pseudocode`, `notation`, `figures` |
| `draft.<section>` | Step 2; section: `intro`, `related_work`, `methods`, `results`, `discussion`, `conclusion`, `abstract`, or `*` for all |
| `draft.<section>_validation` | Cross-agent validation slot in Step 2 (e.g., compare drafted intro vs research-write reference) |
| `review.<check>` | Step 3; check: `numbers`, `citations`, `deep_citations`, `consistency`, `visual_text`, `hedging` |
| `revise` | Step 4 (rare — usually consumes review JSON only) |
| `polish.<check>` | Step 5; check: `golden_thread`, `flow`, `terminology` |
| `finalize.<stage>` | Step 6; stage: `bib_prune`, `latex_package`, `bilingual`, `format_check`, `hard_constraints`, `semantic_drift` |

Add new ids freely as the pipeline grows; keep them lowercase-snake.

## Per-Entry Schema

Each artifact is recorded as a structured entry (not just a path string) under `artifacts.from_research[<key>]` or `artifacts.from_algorithm[<key>]`:

```json
{
  "expected_path": "0_Research/step4_references.bib",
  "resolved_path": "0_Research/step4_references.bib",
  "found": true,
  "severity": "critical",
  "consumed_by": ["draft.intro", "draft.related_work", "draft.discussion", "review.citations", "finalize.bib_prune"],
  "content_hash": "sha256:abc123...",
  "health": {"status": "ok", "entry_count": 87}
}
```

`health.status` ∈ `{ok, sparse, empty, stale, unknown}`. Per-key extra metric fields per the table above.

## Resolution Rules

1. **Path resolution order**: check exact path first. If not found, try common variants (`refs.bib` vs `references.bib`, `figures/` vs `Figures/`) — only if unambiguous.
2. **Partial directories**: e.g., `step5_full_text/` exists but covers only 42 of 87 keys → `health.status = "sparse"`, `health.coverage = "42/87 keys"`. Also add to `artifacts.warnings[]`.
3. **Stale artifacts**: if file `mtime` older than the Algorithm session's `experiment_report.md` → `health.status = "stale"`, warning emitted, NOT blocking.
4. **Symlinks**: resolve, but store the symlink path in `resolved_path` (not the target), keeping the config portable.
5. **Hashing**: SHA-256 of file contents (or sorted dir listing for directories). Skip if `--no-hash` was passed.

## When a Critical Artifact Is Missing

1. Report the specific path checked + which step consumes it (`consumed_by`).
2. Suggest the producer command (`/research-sota`, `/algo-design`, etc.).
3. Offer the user two paths:
   - **Abort**: don't create the journal session; fix the upstream gap first.
   - **Continue with warnings**: proceed; record in `artifacts.critical_missing[]`. Downstream will fail loudly on the gap — intentional.

Do not silently proceed. The whole value of Step 0 is catching gaps before the user has invested time in drafting.

## Producer Commands (for `suggested_command`)

| Artifact | Command |
|---|---|
| `sota_review` | `/research-sota` |
| `gap_analysis` | `/research-gaps` |
| `hypothesis` | `/research-hypothesis` |
| `journal_recommendations` | `/research-hypothesis` |
| `references_bib` | `/research-export` |
| `citation_keys` | `/research-export` |
| `full_text` | `/research-fulltext` |
| `intro_draft` | `/research-write` |
| `related_work_draft` | `/research-write` |
| `architecture_spec` | `/algo-design` |
| `ablation_matrix` | `/algo-design` |
| `analysis_summary` | `/algo-analyze` |
| `figure_catalog` | `/algo-figures` |
| `experiment_report` | `/algo-report` |
| `figures_dir` | `/algo-figures` |
