# `step0_session_config.json` Schema (v1.0)

Authoritative schema for the file produced by `journal-init` and progressively appended to by every downstream `journal-*` skill. All consumers depend on this structure — any new field added here MUST be reflected in the consumer.

## Schema Versioning

`"schema_version"` is the **first field** in the JSON. Current: `"1.0"`. Bump on any breaking change. Downstream skills MUST check it and refuse-with-message on unknown majors.

## Full Example (post-pipeline, all fields populated)

```json
{
  "schema_version": "1.0",
  "session_id": "20260415",
  "paper_slug": "fuzzy-gating-eeg-gaze-social",
  "research_session": "0_Research/",
  "algorithm_session": "Algorithm/20260104_multimodal-social-interaction/",

  "target_journal": "Advanced Engineering Informatics",
  "short_name": "AEI",
  "publisher": "Elsevier",
  "template": "Elsevier CAS (Compact Article Style, double-column)",
  "documentclass": "\\documentclass[a4paper,fleqn]{cas-dc}",
  "page_target": "12-15 pages",
  "word_limit": 8000,
  "abstract_word_limit": 250,
  "citation_style": "elsarticle-num",
  "section_structure": [
    "Abstract", "Introduction", "Related Work",
    "Methods", "Results", "Discussion", "Conclusion"
  ],
  "writing_order": [
    "Methods", "Results", "Introduction",
    "Related Work", "Discussion", "Conclusion", "Abstract"
  ],

  "format_checker_skill": "aei-checker",
  "format_checker_status": "ready",
  "format_checker_path": ".claude/skills/aei-checker/SKILL.md",
  "format_checker_checked_at": "2026-04-15T10:00:00+08:00",

  "import_mode": "import",

  "current_step": 6,
  "review_round": 1,
  "created_at": "2026-04-15T10:00:00+08:00",
  "step1_completed_at": "2026-04-15T15:30:00+08:00",
  "step2_completed_at": "2026-04-16T16:00:00+08:00",
  "step3_completed_at": "2026-04-16T16:30:00+08:00",
  "step4_completed_at": "2026-04-16T17:00:00+08:00",
  "step5_completed_at": "2026-04-16T17:10:00+08:00",
  "step6_completed_at": "2026-04-16T17:30:00+08:00",

  "notes": "Optional human-readable annotations.",

  "artifacts": {
    "from_research": {
      "references_bib": {
        "expected_path": "0_Research/step4_references.bib",
        "resolved_path": "0_Research/step4_references.bib",
        "found": true,
        "severity": "critical",
        "consumed_by": ["draft.intro", "draft.related_work", "draft.discussion", "review.citations", "finalize.bib_prune"],
        "content_hash": "sha256:abc123...",
        "health": {"entry_count": 87, "status": "ok"}
      }
      /* ... 8 more research entries ... */
    },
    "from_algorithm": {
      "architecture_spec": { /* same shape as above */ }
      /* ... 5 more algorithm entries ... */
    },
    "from_existing_draft": {
      "draft_v5_dir":           "8_Manuscript/darft_v5/",
      "drafter_global_config":  "8_Manuscript/DRAFTER_GLOBAL_CONFIG.md",
      "prior_reviewer_report":  "8_Manuscript/REVIEWER_REPORT.md",
      "references_bib_alt":     "8_Manuscript/references.bib",
      "tables_dir":             "8_Manuscript/tables/",
      "draft_figures_dir":      "8_Manuscript/figures/",
      "detected_files": [
        {"path": "8_Manuscript/darft_v5/01_Introduction.md", "kind": "markdown", "sections_detected": ["Introduction"]},
        {"path": "8_Manuscript/darft_v5/03_Results.tex",     "kind": "latex",    "sections_detected": ["Results"]}
      ]
    },
    "warnings": [
      {
        "artifact": "full_text",
        "issue": "coverage_incomplete",
        "detail": "42 of 87 citation keys have full-text entries. Deep citation checks will skip 45 entries."
      }
    ],
    "critical_missing": []
  },

  "artifacts_step1": {
    "preprocess": [
      "Journal/.../step1_preprocess/figure_captions.md",
      "Journal/.../step1_preprocess/table_captions.md",
      "Journal/.../step1_preprocess/pseudocode.md",
      "Journal/.../step1_preprocess/notation_glossary.md",
      "Journal/.../step1_preprocess/equation_plan.md"
    ],
    "blueprint": "Journal/.../step1_blueprint.md"
  },
  "artifacts_step2": {
    "draft_v1_dir":         "Journal/.../step2_draft_v1/",
    "global_config":        "Journal/.../step2_global_config.json",
    "sliding_window_state": "Journal/.../step2_draft_v1/_sliding_window_state.json"
  },
  "artifacts_step3": {
    "review_r1": "Journal/.../step3_review_r1.json"
  },
  "artifacts_step4": {
    "draft_v2_dir": "Journal/.../step4_draft_v2/",
    "revision_log": "Journal/.../step4_draft_v2/_revision_log.md"
  },
  "artifacts_step5": {
    "polished_dir":         "Journal/.../step5_polished/",
    "golden_thread_report": "Journal/.../step5_polished/golden_thread_report.md"
  },
  "artifacts_step6": {
    "final_dir":           "Journal/.../step6_final/",
    "latex_package":       "Journal/.../step6_final/latex/",
    "bilingual_review":    "Journal/.../step6_final/bilingual/",
    "final_check_report":  "Journal/.../step6_final/final_check_report.md",
    "format_check_report": "Journal/.../step6_final/format_check_report.md",
    "hard_constraints":    "Journal/.../step6_final/hard_constraints.json",
    "semantic_drift":      "Journal/.../step6_final/semantic_drift.json"
  },

  "pipeline_verdict": "REVIEW NEEDED",
  "pipeline_verdict_reason": "3 AEI format issues require author action: highlights >85 chars, missing declarations, BST mismatch"
}
```

## Field Groups

### Schema metadata

| Field | Required | Notes |
|---|---|---|
| `schema_version` | yes | `"1.0"`. First field in the JSON. |

### Session identity

| Field | Required | Notes |
|---|---|---|
| `session_id` | yes | `YYYYMMDD` of creation date |
| `paper_slug` | yes | lowercase-hyphenated, ≤40 chars, descriptive of the paper's thesis |
| `research_session` | yes | Path relative to project root. `"0_Research/"` for legacy layouts, `"10_Research/{id}_{slug}/"` for multi-session. |
| `algorithm_session` | yes | Same convention, typically `"Algorithm/{id}_{slug}/"` |

### Target journal specs

All populated from `references/target_journals.md` or from `step8_journal_recommendations.md`. If a field genuinely doesn't apply to the target journal, use `null` rather than omitting — downstream code checks for presence.

| Field | Required | Notes |
|---|---|---|
| `target_journal` | yes | Full official name |
| `short_name` | no | For display |
| `publisher` | yes | "IEEE", "Elsevier", "Springer", "Nature Portfolio", "IOP Publishing", etc. |
| `template` | yes | LaTeX template description |
| `documentclass` | no | Exact `\documentclass{...}` line |
| `page_target` | no | Informational |
| `word_limit` | yes | Integer; body word count |
| `abstract_word_limit` | yes | Integer; abstract-specific |
| `citation_style` | yes | `.bst` name or style name |
| `section_structure` | yes | Ordered list, journal's actual naming |
| `writing_order` | yes | Default: Methods → Results → Intro → Related → Discussion → Conclusion → Abstract |

### Format checker

`journal-finalize` refuses to run unless the expected format-checker skill exists on disk. `journal-init` resolves the expected skill from `target_journals.md`, probes `.claude/skills/{name}/SKILL.md` and `~/.claude/skills/{name}/SKILL.md`, and freezes the result here.

| Field | Required | Notes |
|---|---|---|
| `format_checker_skill` | yes | Slug. Always set, never `null`. |
| `format_checker_status` | yes | `"ready"` or `"missing"`. |
| `format_checker_path` | conditional | Resolved path if status=`"ready"`; `null` if `"missing"`. |
| `format_checker_checked_at` | yes | ISO 8601 timestamp. Bump on re-probe. |

When status is `"missing"`, `journal-init` also appends a `format_checker` entry to `artifacts.warnings`.

### Import mode

| Field | Required | Notes |
|---|---|---|
| `import_mode` | yes | `"fresh"` (no existing draft / user opted to start over) or `"import"` (reconcile against `artifacts.from_existing_draft`). Top-level so downstream can branch quickly. |

When `"import"`, `artifacts.from_existing_draft` MUST be populated with at least `detected_files[]`. When `"fresh"`, `artifacts.from_existing_draft` MAY be omitted or set to `{}`.

### Progress tracking

| Field | Default | Meaning |
|---|---|---|
| `current_step` | `0` | Highest step completed. Updated by each downstream skill on success (append-only, monotonic). |
| `review_round` | `0` | Incremented by `journal-review` each pass. |
| `created_at` | ISO 8601 | UTC or local with offset |
| `step{N}_completed_at` | ISO 8601 | Written by step N on success. N ∈ {1..6}. |
| `notes` | string, optional | Human-readable annotations. Free-form. |

### Artifact inventory (`artifacts`)

`artifacts.from_research` and `artifacts.from_algorithm` map artifact key → **structured entry** (not just a path string). Per-entry shape:

```json
{
  "expected_path": "<rel_path>",
  "resolved_path": "<rel_path or null>",
  "found": true | false,
  "severity": "critical" | "optional",
  "consumed_by": ["dotted.id", ...],
  "content_hash": "sha256:..." | null,
  "health": {"status": "ok" | "sparse" | "empty" | "stale", "<metric>": <value>}
}
```

**`consumed_by`** is a list of dotted ids identifying which downstream step + section consumes this artifact. Vocabulary: `init`, `blueprint`, `draft.{section}`, `review.{check}`, `revise`, `polish.{check}`, `finalize.{stage}`. Lets downstream filter "what do I need" without re-parsing.

**`content_hash`**: SHA-256 of file contents (or concatenated dir listing for directories). `null` if `--no-hash` was passed at init time. Used by downstream to detect upstream drift mid-writing.

**`health`**: deep-check result. See `artifact_inventory.md` for per-artifact health rules.

`artifacts.from_existing_draft` is populated only when `import_mode == "import"`. Free-form key→path map plus a structured `detected_files: [{path, kind, sections_detected}]` list.

`artifacts.warnings`: list of non-blocking issues. Each: `{artifact, issue, detail}`.

`artifacts.critical_missing`: list of blocking gaps. Each: `{artifact, path_checked, suggested_command, consumed_by}`. If non-empty, downstream steps SHOULD refuse to run until resolved.

### Per-step output records (`artifacts_step{N}`)

Each downstream skill appends its own `artifacts_step{N}` object (N=1..6) listing the files it produced. Schema is per-step (see each step's spec). `journal-init` does NOT write these — it only writes `artifacts` (upstream inventory).

### Pipeline verdict (Step 6 only)

| Field | Notes |
|---|---|
| `pipeline_verdict` | `"PASS"` (all checks green) / `"REVIEW NEEDED"` (warnings; manuscript usable) / `"FAIL"` (hard-check failure; do not submit) |
| `pipeline_verdict_reason` | Short string explaining the verdict |

## Downstream-Write Contract

Every `journal-*` skill writes to this config. Rules:

1. **`journal-init` owns the top-level upstream-fact fields** (everything in §Session identity, §Target journal specs, §Format checker, §Import mode, plus `artifacts.from_research` / `artifacts.from_algorithm` / `artifacts.from_existing_draft`). Downstream MUST NOT modify these.
2. **Each downstream step appends**:
   - top-level `step{N}_completed_at`
   - top-level `artifacts_step{N}: {<files produced>}`
   - bumps top-level `current_step = N`
3. **`journal-review` additionally** increments `review_round` and may append warnings to `artifacts.warnings` (e.g., `"upstream artifact hash drifted since init"`).
4. **`journal-finalize` additionally** sets `pipeline_verdict` and `pipeline_verdict_reason`.
5. **Re-init**: if user re-runs `journal-init` on an existing folder, back up the old config to `step0_session_config.json.bak.{timestamp}` before writing fresh. NEVER lose downstream state silently.

## Path Conventions

- All paths stored **relative to project root**, not absolute. Portable across machines.
- Directory paths end in `/`. File paths don't.
- Use forward slashes, even on Windows (BibTeX and LaTeX tooling expect them).

## Migration Notes

If you encounter a config file without `schema_version`, treat it as legacy v0.x. `journal-init --migrate` should:
1. Add `schema_version: "1.0"`.
2. Convert any string-form `consumed_by` to a list.
3. Convert any flat `artifacts.from_research[key] = "<path>"` to the structured entry shape.
4. Back up the original to `.bak.{timestamp}`.
