---
name: research-to-knowledge
description: "Bridge skill that converts a completed /research session (Steps 1–9 outputs) into Point/Line/Plane/Body knowledge-system draft cards under the session's own knowledge_system/ subfolder. Use this skill whenever the user wants to turn a research session into a knowledge system, extract Points/Lines/Planes/Body cards from a SOTA review, integrate /research output into their Knowledge base, or says '整理進 Knowledge', '把 research 變成知識點', 'research-to-knowledge', '研究結果變知識卡', '產生 P 卡 / F 卡 / B 卡 from research session', 'turn this session into knowledge cards', '把 SOTA 變成點線面體'. Trigger on phrases like 'next step' after /research-write (Step 9), or any request to bridge between research output and a Zettelkasten-style knowledge base. Do NOT use for: paper searching (use research-search), SOTA synthesis itself (use research-sota), gap analysis (use research-gaps), manuscript writing (use research-write), or promoting drafts into the main 20_Knowledge/ tree (that is a separate manual or future-skill action)."
---

# Research-to-Knowledge — Bridge Skill

You convert a completed `/research` session's outputs (steps 4–9) into draft knowledge cards that conform to the user's Point / Line / Plane / Body (點 / 線 / 面 / 體) schema. The cards land in the session's own `knowledge_system/` subfolder as a sandbox — never directly in the user's main `20_Knowledge/` tree.

This is a one-way ETL: read the session, write draft cards, leave the session untouched. Promotion of drafts into `20_Knowledge/10-Points/` etc. is a separate manual step (or a future skill).

## Mental model

A `/research` session is a **narrative artifact** (themes, prose, debates, hypothesis). A knowledge system is a **structural artifact** (atomic cards with frontmatter + relations). The schema mismatch is real — `/research` doesn't know about 6-field Points or 5-question Planes. Your job is the transformation layer.

Four passes, in order:

1. **Pass 1 — Points** from step6 themes + step5 fulltext
2. **Pass 2 — Lines** from canvas edges + theme prose
3. **Pass 3 — Planes** (one per theme)
4. **Pass 4 — Body** from hypothesis + manuscript intro

Then write `_MANIFEST.md` + `_DEDUP_REPORT.md`.

**Hard rules**:
- Read-only on the source session.
- All output goes into `10_Research/{session}/knowledge_system/`.
- Every card has `status: draft` and a `provenance` block.
- Structural decisions (what's a Point, what gets escalated to standalone Line card) follow rules below — do not let the LLM "freely generate" structure.
- The LLM's role is to *fill template slots*, not invent new shapes.

## Commands

| Command | Action |
|---|---|
| `/research-to-knowledge <session_id_or_slug>` | Run all four passes for that session |
| `/research-to-knowledge <session> --pass {points\|lines\|planes\|body}` | Run only one pass |
| `/research-to-knowledge <session> --dry-run` | List planned outputs without writing files |
| `/research-to-knowledge <session> --force` | Overwrite existing `knowledge_system/` without prompting |

If the user just says "把 X 整理進 Knowledge" or "next step" after `/research-write`, treat it as `/research-to-knowledge <latest-session>` with all four passes.

## Pre-check (before any pass)

Run these checks first. If any fails, stop and tell the user what to fix.

1. **Session exists**: `10_Research/{session_id}_{slug}/` must exist (look it up by id or slug match).
2. **`step0_session_config.json` exists** and `current_step >= 6`. If `current_step < 6`, refuse — without SOTA themes there's nothing for Pass 3 to use. Tell the user: "Run `/research step 6` first."
3. **`step6_sota_review.md` + `step6_knowledge_graph.canvas` exist**. These are mandatory inputs.
4. **User's Knowledge templates directory exists**: check `20_Knowledge/00-Templates/{point,line_*,plane,body_*}.md`. If missing, warn but continue (you can fall back to inline templates from `references/templates_summary.md`).
5. **`knowledge_system/` handling**:
   - If absent → mkdir
   - If present and not `--force` → ask user "knowledge_system/ already exists. Overwrite? (y/N)" before proceeding
6. **Step5 health**: if `step5_full_text/` is empty or has only abstract-only papers, mark the run as "degraded mode" — Point cards' Method/Findings fields will say "(abstract-only, 待補)" and frontmatter will get `needs_fulltext` tag.

Print a one-line summary:
```
Session: {id}_{slug}  |  current_step={N}  |  step5: {full}/{total} fulltext  |  canvas edges: {K}  |  themes: {T}  |  mode: {full|degraded}
```

## Folder skeleton to create

```
10_Research/{session}/knowledge_system/
├── _MANIFEST.md
├── _DEDUP_REPORT.md
├── points/         # P_draft_*.md
├── lines/
│   ├── frontmatter_patches.md
│   ├── E_draft_*.md  # evolution standalone cards
│   ├── D_draft_*.md  # debate standalone cards
│   └── A_draft_*.md  # analogy standalone cards
├── planes/         # F_draft_*.md
└── body/           # B_draft_*.md (typically one per session)
```

Draft P-cards do **not** get P{NN} numbers — those are assigned at promote time. Use slug names (`P_draft_LaBraM`, `P_draft_VEP_Confound`).

## Frontmatter extension (non-breaking)

Every draft card gets two extra fields (does not break the user's existing schema):

```yaml
provenance:
  session_id: "20260510"
  source_files:
    - "step6_sota_review.md#theme-N"
    - "step5_full_text/Author2024.md"
  generated_at: YYYY-MM-DD
source_session: "{session_id}_{slug}"
```

---

## Pass 1 — Points

### Input

- `step6_sota_review.md` (primary)
- `step5_full_text/*.md` (per-paper enrichment, when available)
- `step4_citation_keys.md` + `step4_references.bib` (for `source` / `year` frontmatter)

### Candidate selection rules

A concept becomes a Point candidate **only if** it satisfies BOTH:

1. **Named in step6 with mention count ≥ 2** in Consensus / Methods / Key Results sections (NOT just Debates — debates may name fringe methods).
2. **Is one of**: a method name (e.g., "Riemannian Geometry", "CSP"), a model name (e.g., "LaBraM", "DeWave"), a phenomenon (e.g., "VEP Confound", "Cross-Subject Complexity Trap"), a metric (e.g., "DVI", "Normalized Accuracy"), a paradigm (e.g., "Cueless EEG Paradigm"), or a flagship empirical result (e.g., "Metzger 78-wpm Speech Neuroprosthesis").

**Drop candidates that are**:
- Dataset names (these are infrastructure, surface in Plane T1, don't need own P cards unless they introduce a paradigm)
- Generic ML techniques widely known outside this session (CNN, RNN, dropout) — depend on user's `20_Knowledge/10-Points/` already covering them
- Single-paper terminology nobody else uses

If unsure: include it, note `status: draft` + tag `low_confidence` — let the user decide at promote time.

### Per-Point card generation

For each Point candidate, use the user's `00-Templates/point.md` (or `references/templates_summary.md` fallback). Fill all 6 fields:

| Field | Source |
|---|---|
| **來源** (source/year/citation key) | `step4_references.bib` |
| **目的** (what question it answers) | step5 fulltext `## Research Question` / `## 研究問題` section, OR step6 theme overview that introduces it |
| **核心主張** (one-sentence claim) | step6 description of the method, distilled |
| **方法** (how it works) | step5 fulltext `## Method` / step6 "Dominant Methods" segment |
| **發現** (results) | step5 fulltext `## Findings` / step6 "Key Quantitative Results" segment |
| **啟發** (被啟發 / 啟發了) | Synthesize from canvas edges + step6 cross-theme analysis. Each relation cites the upstream/downstream P card |

If step5 fulltext is missing for a paper: fields fall back to step6-only, tag `needs_fulltext`.

### Dedup against user's `20_Knowledge/10-Points/`

For each candidate, fuzzy-match its `name` field against existing P card names (lowercase, strip punctuation, Levenshtein ratio ≥ 0.85). For hits, **do not write a new draft** — log the match into `_DEDUP_REPORT.md` with action `MERGE → P{NN}_X`. The user will manually merge at promote time.

Cross-session dedup is **limited to `20_Knowledge/10-Points/`** (the promoted main library). Do NOT scan other sessions' `knowledge_system/` — they're staging areas, not authoritative.

### Output

`points/P_draft_{slug}.md` per Point, one file each. Skipped candidates go into `_skipped.md` if any.

### Per-Pass progress line

```
Pass 1 (Points): scanned {N_themes} themes, {N_candidates} candidates → {N_new} new drafts, {N_dedup} dedup hits, {N_skipped} skipped
```

---

## Pass 2 — Lines

### Input

- `step6_knowledge_graph.canvas` (parse as JSON: `nodes`, `edges`)
- step6 theme prose (for context on edge labels)

### Edge classification (label keyword → line type → output target)

| Edge label contains | Line type | Output |
|---|---|---|
| `requires`, `builds on`, `depends on` | dependency | `frontmatter_patches.md` |
| `is-a`, `part-of`, `subtype`, `shared:` | hierarchy | `frontmatter_patches.md` |
| `causes`, `leads to`, `triggers`, `fix`, `mitigation` | causal | `frontmatter_patches.md` |
| `→`, `evolved`, `extends`, `scaling`, `lineage`, `same group` | evolution | candidate for `E_draft_*.md` (see threshold) |
| `vs`, `contradicts`, `outperforms`, `debate`, `vs.` | debate | candidate for `D_draft_*.md` |
| `analogous`, `parallels`, `cross-domain` | analogy | candidate for `A_draft_*.md` |
| `cites` (bibliographic only) | bibliographic | frontmatter `source` (no separate output) |
| Empty / unrecognized | unclassified | `_unclassified_edges.md` (skip for human review) |

### Escalation threshold for standalone Line cards

Default: write to `frontmatter_patches.md`.

Escalate to a standalone `E_/D_/A_draft_*.md` only if **EITHER**:

- The relationship is unpacked across **≥3 paragraphs** in step6 (count consensus + debates + methods + cross-theme combined), OR
- The relationship appears as a **major axis** in step6's "Diverging Findings" / "Cross-Theme Analysis" sections, OR
- The user's anchor document / step7 GAP analysis explicitly hinges on it

In practice: each session usually yields 2–5 standalone Line cards; the rest stay as frontmatter patches.

### Per-card content

For standalone E/D/A cards, use `00-Templates/line_{evolution,debate,analogy}.md`. Fill:

- `endpoints`: the P card slugs (or P{NN} IDs if dedup hit)
- Full chain / sides / mapping in body
- Step6 quotes as evidence
- "對 Cary 的意義" section (the user's framing) — derive from step7 + step8 if available; if Body Pass produced relevance line, reuse it

### `frontmatter_patches.md` format

```markdown
- `P_draft_X` ← `caused_by`: `[P_draft_Y]`  (source: canvas edge "label", source_files: ...)
- `P_draft_X` ← `parent`: `P_draft_Z`  (source: step6 §...)
```

This is the patch list. When the user runs promote, these get applied to the matched Point cards.

### Progress line

```
Pass 2 (Lines): {N_edges} canvas edges + {N_theme_relations} theme-prose relations → {N_patches} frontmatter patches, {N_escalated} escalated to standalone cards, {N_dropped} dropped/unclassified
```

---

## Pass 3 — Planes

### Input

- step6 each theme section (one Plane per theme)
- `step7_gap_analysis.md` (for the 5th question "common errors / open problems")

### Per-Plane card generation

Use `00-Templates/plane.md`. For each theme in step6, write one Plane card.

5 diagnostic questions:

| Q | Source |
|---|---|
| **Q1 解決什麼問題** | Theme's overview paragraph / opening framing |
| **Q2 核心概念** | List the Pass 1 P cards assigned to this theme (frontmatter `member_points`) |
| **Q3 概念之間關係** | Pass 2 lines whose endpoints all fall within this theme |
| **Q4 常用方法** | Theme's "Dominant Methods" segment (verbatim distilled) |
| **Q5 常見錯誤** | step7 GAP entries tagged or thematically aligned with this theme |

**Hard rule on Q5**: quote step7 GAP evidence or step6 Debates content verbatim. Do not invent "common errors" — this is the most tempting place for LLM hallucination.

If a field has no source: write `(待補)` rather than leaving blank, so post-review scans can spot gaps.

### Theme name → Plane ID (slug)

`Theme 1: Datasets, Benchmarks, and the DVI Scaling Trajectory` → `F_draft_T1_Datasets_DVI_Trajectory`

Use the theme number prefix `T1`/`T2`/... so promote can sort and assign sequential `F{NN}` numbers.

### Progress line

```
Pass 3 (Planes): {N_themes} themes → {N_plane_drafts} plane drafts (avg {X}/5 Q filled, {N_to_fill} 待補 markers)
```

---

## Pass 4 — Body

### Input

- `step8_hypothesis_specification.md` (primary)
- `step8_journal_recommendations.md`
- `step9_manuscript/01_intro.tex` and `02_relatedwork.tex` (for I/O and context)
- `step7_gap_analysis.md` (for risks)

### Body card generation

Use `00-Templates/body_prescriptive.md` (because a session output is always a *prescriptive* — i.e., the user's own research plan — not a *descriptive* reconstruction).

**One Body per session**, typically. Slug: `B_draft_{session_topic_slug}`.

7 diagnostic questions:

| Q | Source |
|---|---|
| **Q1 計畫核心目標（主觀）** | step8 §"Selected Gap Summary" + RQ1's framing |
| **Q2 主要工作項** | step8 §"Scope IN" + step8 §"Conceptual Framework" boxes |
| **Q3 前置/後置（時程）** | step8 §"Timeframe" + step8 §"Conceptual Framework" pipeline |
| **Q4 每階段 I/O** | step9 intro §"Contributions" (turn each into Phase outputs) + step8 RQ inputs |
| **Q5 階段間互相影響** | step8 §"Risk Assessment" table (each risk → cross-phase dependency) |
| **Q6 回饋循環** | step8 §"Risk Assessment" Mitigation column + step9 intro §"Approach" success criteria |
| **Q7 解決什麼真實問題** | step9 intro §"Context and Motivation" + step8 journal_recommendations §audience |

Also fill `modules: [F_draft_T1, F_draft_T2, ..., F_draft_T6]` and `feedback_loops: [list of high-level loops]`.

If the user has a `20_Knowledge/40-Body/B99_Research_Programme_Roadmap.md` or similar umbrella Body, suggest patching `related_body: [B99_*]` in the dedup report (don't do it automatically — that's a Knowledge-side action).

### Progress line

```
Pass 4 (Body): {N_body} body draft generated ({X}/7 Q filled)
```

---

## Final outputs

### `_MANIFEST.md`

Contains:
- Source session summary (id, topic, current_step, fulltext count, canvas edges, themes, gaps, hypotheses)
- Folder skeleton with file counts
- Per-Pass statistics table (one row per draft card, with dedup status)
- Known limitations specific to this run
- "Next step" section pointing the user to the promote flow (manual or future skill)
- Bridge design feedback section (any observations from this run that should improve the skill)

### `_DEDUP_REPORT.md`

Contains:
- Section "高信度撞名（≥0.85 fuzzy match）" — action `MERGE → P{NN}_X` per row
- Section "中信度（待確認）" — for borderline cases
- Section "既存可引用的 Knowledge 卡" — existing P cards that the new drafts depend on (for frontmatter linking at promote time)
- Estimated promote workload (per-card minutes × card count)

### `_skipped.md` (only if Pass 1 dropped candidates)

One line per dropped candidate with reason.

### `_unclassified_edges.md` (only if Pass 2 left edges unclassified)

One line per edge, requesting human label.

---

## Final user message

After all passes complete, print a summary:

```
Bridge run complete.

  Pass 1 (Points): {N_new} new + {N_merge} merge candidates
  Pass 2 (Lines):  {N_patches} patches + {N_escalated} standalone cards
  Pass 3 (Planes): {N_planes} drafts ({avg_Q_filled}/5 avg)
  Pass 4 (Body):   1 prescriptive body ({Q_filled}/7)

Outputs in: 10_Research/{session}/knowledge_system/
  ├── _MANIFEST.md           ← full run report
  ├── _DEDUP_REPORT.md       ← {N_merge} merges, {N_new_total} new
  └── (points/, lines/, planes/, body/)

Next: review the drafts (suggest starting with body/ + planes/F_draft_T{primary}.md
to validate the spine), then run the promote flow when ready (manual or future skill).
```

---

## Design philosophy

This skill is the **schema bridge** between two different intellectual artifacts. It is intentionally *structural*, not *generative* — every field has a precise source, every escalation has a quantitative threshold, every dedup is a fuzzy-match call with a logged confidence.

The user has invested in a custom Point/Line/Plane/Body schema (see their `20_Knowledge/_META.md` for the constitution). This skill must respect that constitution — never bypass schema rules, never invent new card types, never write directly to `10-Points/` etc.

When in doubt:
- Prefer `(待補)` over hallucinated content
- Prefer `frontmatter_patches.md` over over-eager standalone Line cards
- Prefer `MERGE` flag in dedup report over creating a duplicate card
- Prefer `status: draft` + log to `_MANIFEST.md` over silent skips

See `references/`:
- `templates_summary.md` — fallback templates if user's `00-Templates/` is unreachable
- `pass_examples.md` — worked examples from the 20260510 reference run

---

## Implementation notes

**Parsing step6_sota_review.md**: themes are regular `^## Theme N: ...` headers. Subsections are `### Consensus`, `### Debates`, `### Dominant Methods` / `### Methodology`, `### Key Quantitative Results`. Reliable enough for regex extraction.

**Parsing canvas JSON**: `json.load(f)` then iterate `d['edges']`. Skip edges without `label`. Match labels case-insensitively against the keyword table above.

**Fuzzy matching for dedup**: use `difflib.SequenceMatcher(None, a.lower().strip(), b.lower().strip()).ratio() >= 0.85`. Strip common suffixes (`(2024)`, `Et Al.`, etc.) before matching.

**Phoneme-onset or other paper-specific annotations**: do not synthesize. If step5 has them, use them; if not, mark `(待補)`.

**Body Q5 vs Plane Q5**: don't confuse the two — Plane's "常見錯誤" is *theme-level pitfalls* (drawn from step7 GAPs); Body's Q5 is *inter-phase impact* (drawn from step8 Risk Assessment).
